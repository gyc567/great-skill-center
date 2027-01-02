#!/usr/bin/env python3
"""Download public X/Twitter post media (video/GIF/photo) without an API key.

Primary route: FxTwitter (FxEmbed) public JSON -> video.twimg.com MP4 variant.
Fallback route: vxTwitter public JSON.
Public posts only. No cookies, no login, no private/protected bypass.
Stdlib only (Python 3.9+).
"""
import argparse, hashlib, http.client, json, os, re, shutil, subprocess, sys, time
import urllib.request, urllib.error
from datetime import datetime, timezone
from pathlib import Path

UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36"
ID_RE = re.compile(r"(?:status|statuses)/(\d{5,25})")
BARE_RE = re.compile(r"^\d{5,25}$")
RES_RE = re.compile(r"/(?:vid|ext_tw_video_thumb)/(\d+)x(\d+)/|/(\d+)x(\d+)/")

def parse_id(s: str) -> str:
    s = s.strip()
    if BARE_RE.match(s):
        return s
    m = ID_RE.search(s)
    if m:
        return m.group(1)
    raise ValueError(f"cannot parse tweet id from: {s!r}")

def http_json(url: str, timeout=25):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8", "replace"))

def fetch_tweet(tid: str):
    """Return (source, tweet_dict). Raises RuntimeError with a plain reason."""
    errors = []
    for source, url in [
        ("fxtwitter", f"https://api.fxtwitter.com/i/status/{tid}"),
        ("fxtwitter", f"https://api.fxtwitter.com/status/{tid}"),
        ("vxtwitter", f"https://api.vxtwitter.com/Twitter/status/{tid}"),
    ]:
        try:
            data = http_json(url)
        except urllib.error.HTTPError as e:
            errors.append(f"{source} HTTP {e.code}")
            if e.code == 429:
                time.sleep(5)
            continue
        except Exception as e:  # network / JSON
            errors.append(f"{source} {type(e).__name__}: {e}")
            continue
        tweet = data.get("tweet") or data.get("status") or data
        if isinstance(tweet, dict) and (tweet.get("media") or tweet.get("media_extended") or tweet.get("text")):
            return source, tweet
        errors.append(f"{source} empty/tombstone response")
    raise RuntimeError("no public media payload (" + "; ".join(errors) + "). "
                       "Post may be private, deleted, age-restricted, or the mirror is down.")

def variants_of(video: dict):
    out = []
    for f in video.get("formats") or []:
        url = f.get("url") or ""
        if url and ".mp4" in url:
            out.append({"url": url, "bitrate": f.get("bitrate") or 0,
                        "container": f.get("container") or "mp4"})
    url = video.get("url") or ""
    if url and ".mp4" in url and all(v["url"] != url for v in out):
        out.append({"url": url, "bitrate": video.get("bitrate") or 0, "container": "mp4"})
    for v in out:
        m = RES_RE.search(v["url"])
        if m:
            w, h = int(m.group(1) or m.group(3)), int(m.group(2) or m.group(4))
            v["width"], v["height"] = w, h
    return out

def collect_media(tweet: dict):
    """Normalize FxTwitter / vxTwitter shapes -> list of media items."""
    items = []
    media = tweet.get("media") or {}
    videos = []
    if isinstance(media, dict):
        videos = list(media.get("videos") or [])
        for it in media.get("all") or []:
            if it.get("type") in ("video", "gif") and it not in videos:
                videos.append(it)
    for v in videos:
        vs = variants_of(v)
        if vs:
            items.append({"kind": v.get("type") or "video", "variants": vs,
                          "thumbnail": v.get("thumbnail_url") or v.get("thumbnail") or "",
                          "duration": v.get("duration")})
    for it in tweet.get("media_extended") or []:  # vxTwitter
        if it.get("type") in ("video", "gif") and it.get("url"):
            items.append({"kind": it["type"],
                          "variants": [{"url": it["url"], "bitrate": 0, "container": "mp4"}],
                          "thumbnail": it.get("thumbnail_url") or "", "duration": None})
    photos = []
    if isinstance(media, dict):
        for p in media.get("photos") or []:
            if p.get("url"):
                photos.append(p["url"])
    return items, photos

def pick_variant(variants, quality: str):
    if quality == "best":
        return max(variants, key=lambda v: (v.get("bitrate") or 0,
                                            (v.get("width") or 0) * (v.get("height") or 0)))
    if quality == "worst":
        return min(variants, key=lambda v: (v.get("bitrate") or 10**12))
    try:
        cap = int(quality)
    except ValueError:
        return pick_variant(variants, "best")
    under = [v for v in variants if min(v.get("width") or 10**6, v.get("height") or 10**6) <= cap] or variants
    return max(under, key=lambda v: (v.get("bitrate") or 0))

def download(url: str, dest: Path):
    """Download with Range-resume: video.twimg.com can close a stream early
    (observed 2027-01-02: a 30s 640x360 MP4 stopped at exactly 160,000 bytes
    and ffprobe reported 'partial file'). Never trust a short read."""
    tmp = dest.with_suffix(dest.suffix + ".part")
    tmp.unlink(missing_ok=True)
    total = None; size = 0; CHUNK = 131072  # explicit 128 KiB ranges
    stalls = 0
    with open(tmp, "wb") as f:
        while total is None or size < total:
            end = size + CHUNK - 1
            if total is not None:
                end = min(end, total - 1)
            req = urllib.request.Request(
                url, headers={"User-Agent": UA, "Range": f"bytes={size}-{end}"})
            body = b""
            try:
                with urllib.request.urlopen(req, timeout=60) as r:
                    if r.status == 200:  # range ignored: take whole body once
                        body = r.read()
                        f.seek(0); f.truncate(); f.write(body)
                        size = total = len(body); break
                    cr = r.headers.get("Content-Range") or ""
                    m = re.search(r"/(\d+)\s*$", cr)
                    if m:
                        total = int(m.group(1))
                    try:
                        while True:
                            part = r.read(16384)
                            if not part:
                                break
                            body += part
                    except http.client.IncompleteRead as e:
                        body += e.partial or b""  # keep bytes, resume next range
            except Exception:
                stalls += 1
                if stalls > 10:
                    raise
                time.sleep(min(2 * stalls, 10)); continue
            if not body:
                stalls += 1
                if stalls > 10:
                    break
                time.sleep(1); continue
            stalls = 0
            f.write(body); size += len(body)
    if total is not None and size < total:
        raise RuntimeError(f"incomplete download: {size}/{total} bytes after retries")
    h = hashlib.sha256(); head = b""
    with open(tmp, "rb") as f:
        while True:
            chunk = f.read(1 << 16)
            if not chunk:
                break
            if len(head) < 16:
                head += chunk[:16]
            h.update(chunk)
    if size == 0 or b"ftyp" not in head[:16] and dest.suffix == ".mp4":
        tmp.unlink(missing_ok=True)
        raise RuntimeError(f"downloaded file is not a valid MP4 (size={size}, head={head!r})")
    tmp.replace(dest)
    return size, h.hexdigest()

def author_of(tweet):
    a = tweet.get("author") or {}
    if isinstance(a, dict):
        return a.get("screen_name") or a.get("username") or a.get("name") or "unknown"
    return tweet.get("user_screen_name") or tweet.get("user_name") or "unknown"

def process(ref, args):
    tid = parse_id(ref)
    source, tweet = fetch_tweet(tid)
    items, photos = collect_media(tweet)
    author = author_of(tweet)
    info = {"tweet_id": tid, "author": author, "source_api": source,
            "url": f"https://x.com/{author}/status/{tid}",
            "text": (tweet.get("text") or "")[:280],
            "videos": [{"kind": it["kind"], "duration": it["duration"],
                        "variants": it["variants"]} for it in items],
            "photos": photos}
    if args.info:
        print(json.dumps(info, ensure_ascii=False, indent=2)); return info
    if not items and not (args.images and photos):
        raise RuntimeError(f"tweet {tid} has no downloadable video/GIF"
                           + (" (photos only; use --images)" if photos else ""))
    outdir = Path(args.output).expanduser(); outdir.mkdir(parents=True, exist_ok=True)
    saved = []
    for i, it in enumerate(items, 1):
        v = pick_variant(it["variants"], args.quality)
        name = f"x_{author}_{tid}" + (f"_{i}" if len(items) > 1 else "") + ".mp4"
        dest = outdir / name
        if dest.exists() and not args.force:
            print(f"skip existing {dest}"); saved.append(str(dest)); continue
        if args.url_only:
            print(v["url"]); saved.append(v["url"]); continue
        size, sha = download(v["url"], dest)
        rec = {**{k: info[k] for k in ("tweet_id", "author", "url", "source_api")},
               "file": str(dest), "bytes": size, "sha256": sha,
               "variant": v, "downloaded_at": datetime.now(timezone.utc).isoformat()}
        with open(outdir / "manifest.jsonl", "a", encoding="utf-8") as mf:
            mf.write(json.dumps(rec, ensure_ascii=False) + "\n")
        print(f"saved {dest} ({size/1e6:.2f} MB, sha256 {sha[:12]}…)")
        saved.append(str(dest))
        if args.mp3:
            if not shutil.which("ffmpeg"):
                print("warn: ffmpeg not found, MP3 skipped", file=sys.stderr)
            else:
                mp3 = dest.with_suffix(".mp3")
                subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(dest),
                                "-vn", "-codec:a", "libmp3lame", "-q:a", "2", str(mp3)],
                               check=True)
                print(f"saved {mp3}")
    if args.images:
        for i, purl in enumerate(photos, 1):
            ext = ".jpg" if ".jpg" in purl or "format=jpg" in purl else ".png"
            dest = outdir / f"x_{author}_{tid}_photo{i}{ext}"
            if dest.exists() and not args.force:
                print(f"skip existing {dest}"); continue
            size, _ = download(purl, dest)
            print(f"saved {dest} ({size/1e6:.2f} MB)")
            saved.append(str(dest))
    return {**info, "saved": saved}

def ytdlp_bin():
    """$YTDLP_BIN, else yt-dlp on PATH."""
    env = os.environ.get("YTDLP_BIN")
    if env:
        return env
    return shutil.which("yt-dlp")

def process_ytdlp(ref, args):
    """Fallback engine: yt-dlp. Handles HLS/broadcast/long video and
    posts the FxTwitter mirror misses. Install: pip install yt-dlp"""
    YTDLP = ytdlp_bin()
    if not YTDLP:
        raise RuntimeError("yt-dlp not found: pip install yt-dlp (or set YTDLP_BIN)")
    tid = parse_id(ref)
    url = ref if ref.startswith("http") else f"https://x.com/i/status/{tid}"
    outdir = Path(args.output).expanduser(); outdir.mkdir(parents=True, exist_ok=True)
    if args.quality == "best":
        fmt = "best[ext=mp4]/best"
    elif args.quality == "worst":
        fmt = "worst[ext=mp4]/worst"
    else:
        fmt = f"best[ext=mp4][height<={int(args.quality)}]/best[ext=mp4]/best"
    cmd = [str(YTDLP), "--no-playlist", "--retries", "30",
           "--fragment-retries", "30", "--retry-sleep", "2", "-f", fmt,
           "-o", str(outdir / "x_%(uploader)s_%(id)s.%(ext)s"),
           "--print", "after_move:%(filepath)s", url]
    if args.force:
        cmd.insert(2, "--force-overwrites")
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=1800)
    if r.returncode != 0:
        raise RuntimeError("yt-dlp failed: " + (r.stderr or r.stdout)[-500:])
    files = [ln.strip() for ln in r.stdout.splitlines() if ln.strip().startswith("/")]
    for fp in files:
        p = Path(fp); data = p.read_bytes()
        rec = {"tweet_id": tid, "url": url, "source_api": "yt-dlp",
               "file": fp, "bytes": len(data),
               "sha256": hashlib.sha256(data).hexdigest(),
               "downloaded_at": datetime.now(timezone.utc).isoformat()}
        with open(outdir / "manifest.jsonl", "a", encoding="utf-8") as mf:
            mf.write(json.dumps(rec, ensure_ascii=False) + "\n")
        print(f"saved {fp} ({len(data)/1e6:.2f} MB, via yt-dlp)")
    return {"tweet_id": tid, "saved": files}

def main():
    ap = argparse.ArgumentParser(description="Download public X/Twitter video/GIF/photo (no API key).")
    ap.add_argument("refs", nargs="*", help="tweet URL(s) or numeric id(s)")
    ap.add_argument("--batch", help="text file, one tweet URL/id per line (# = comment)")
    ap.add_argument("-o", "--output", default="downloads/x", help="output directory")
    ap.add_argument("-q", "--quality", default="best",
                    help="best | worst | max short side px, e.g. 720")
    ap.add_argument("--info", action="store_true", help="print metadata + variants, do not download")
    ap.add_argument("--url-only", action="store_true", help="print direct MP4 URL(s) only")
    ap.add_argument("--images", action="store_true", help="also download photos (original size)")
    ap.add_argument("--mp3", action="store_true", help="also extract MP3 via ffmpeg")
    ap.add_argument("--force", action="store_true", help="overwrite existing files")
    ap.add_argument("--sleep", type=float, default=1.0, help="seconds between batch items")
    ap.add_argument("--engine", choices=["auto", "fx", "ytdlp"], default="auto",
                    help="auto=FxTwitter first, yt-dlp fallback; fx/ytdlp=force one")
    args = ap.parse_args()
    refs = list(args.refs)
    if args.batch:
        refs += [ln.strip() for ln in Path(args.batch).read_text(encoding="utf-8").splitlines()
                 if ln.strip() and not ln.strip().startswith("#")]
    if not refs:
        ap.error("give at least one tweet URL/id or --batch FILE")
    failed = 0
    for i, ref in enumerate(refs):
        if i:
            time.sleep(args.sleep)
        try:
            if args.engine == "ytdlp" and not (args.info or args.url_only):
                process_ytdlp(ref, args)
            else:
                process(ref, args)
        except Exception as e:
            if args.engine == "auto" and not (args.info or args.url_only):
                print(f"fx route failed ({e}); trying yt-dlp…", file=sys.stderr)
                try:
                    process_ytdlp(ref, args); continue
                except Exception as e2:
                    e = e2
            failed += 1
            print(f"FAIL {ref}: {e}", file=sys.stderr)
    sys.exit(1 if failed else 0)

if __name__ == "__main__":
    main()
