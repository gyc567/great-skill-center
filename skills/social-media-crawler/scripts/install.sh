#!/usr/bin/env bash
# 安装 social-media-crawler 所需的 catbus CLI（MIT，© 2026 cv-cat / tommyapi）
# 用法: bash scripts/install.sh
set -euo pipefail

log() { printf '\033[36m[install]\033[0m %s\n' "$*"; }
err() { printf '\033[31m[install]\033[0m %s\n' "$*" >&2; }

# 1. Node 版本门槛
if ! command -v node >/dev/null 2>&1; then
  err "未找到 node。请先安装 Node 22.22.2+ / 24.15+ / 26+，再重跑本脚本。"
  exit 1
fi
NODE_V="$(node -v)"
NODE_MAJOR="$(node -p 'process.versions.node.split(".")[0]')"
NODE_MINOR="$(node -p 'process.versions.node.split(".")[1]')"
log "检测到 Node ${NODE_V}"

if [ "$NODE_MAJOR" -lt 22 ]; then
  err "Node 版本过低（${NODE_V}），需要 22.22.2+ / 24.15+ / 26+。"
  exit 1
fi
if [ "$NODE_MAJOR" -eq 22 ] && [ "$NODE_MINOR" -lt 22 ]; then
  err "Node 22 需要 22.22.2+，当前 ${NODE_V}。建议升级到 Node 24 LTS。"
  exit 1
fi
if [ "$NODE_MAJOR" -eq 24 ] && [ "$NODE_MINOR" -lt 15 ]; then
  err "Node 24 需要 24.15+，当前 ${NODE_V}。"
  exit 1
fi

# 2. 安装 catbus-cli
if command -v catbus >/dev/null 2>&1; then
  log "已存在 catbus：$(command -v catbus)"
else
  log "安装 catbus-cli（MIT）…"
  npm i -g catbus-cli
fi

# 3. 自检
log "自检："
catbus version
catbus doctor || true

log "完成。用 'catbus --help' 查看用法；登录用 'catbus <platform> auth login' 扫码。"
