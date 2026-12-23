#!/usr/bin/env python3
"""Validate project.json locks, state machine, confirmations, QC evidence."""
import argparse, json, sys
STATES=["topic","script","voice","firstframe","video","assembly","publish","review","done"]
LOCKS={"nova_gender":"female","heroine_gender":"female","height_ratio":1.12,"heroine_voice":"multi_female_vv_v3_uranus_bigtts","nova_voice_hz":189,"bgm":"bgm-free-mixkit270.mp3","bgm_volume":0.35,"lufs":-16,"burned_ai_label":False,"platform_ai_declaration":True}
def check(p):
    e=[]
    if p.get("state") not in STATES+["blocked"]: e.append(f"bad state {p.get('state')}")
    if p.get("state")=="blocked" and not p.get("blocked_reason"): e.append("blocked without reason")
    locks=p.get("locks",{})
    for k,v in LOCKS.items():
        if locks.get(k)!=v: e.append(f"lock {k}={locks.get(k)!r} != {v!r}")
    idx=STATES.index(p["state"]) if p.get("state") in STATES else -1
    conf=p.get("confirmations",{})
    if idx>=STATES.index("firstframe") and not conf.get("script"): e.append("script not confirmed")
    if idx>=STATES.index("video") and not conf.get("firstframe"): e.append("firstframe not confirmed")
    if idx>=STATES.index("publish") and not conf.get("publish"): e.append("publish not confirmed (no auto-publish)")
    qc=p.get("qc",{})
    for m in qc.get("height_measurements",[]):
        if not (1.10<=m<=1.14): e.append(f"height {m} outside 1.10-1.14")
    if qc.get("nova_f0_hz") is not None and not (180<=qc["nova_f0_hz"]<=198): e.append("nova F0 outside 180-198Hz")
    for r in qc.get("speech_rate_wps",[]):
        if not (2.6<=r<=3.1): e.append(f"speech rate {r} outside 2.6-3.1 wps")
    if idx>=STATES.index("assembly"):
        if qc.get("black_block"): e.append("black block present")
        if qc.get("watermark"): e.append("watermark present")
        if qc.get("subtitle_overflow"): e.append("subtitle overflow")
    if idx>=STATES.index("review") and not p.get("publish",{}).get("url"): e.append("published without URL evidence")
    return e
if __name__=="__main__":
    ap=argparse.ArgumentParser(); ap.add_argument("file"); a=ap.parse_args()
    p=json.load(open(a.file,encoding="utf-8")); errs=check(p)
    [print("ERROR "+x) for x in errs]; print("PASS" if not errs else f"FAIL {len(errs)} errors"); sys.exit(1 if errs else 0)
