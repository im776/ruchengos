#!/usr/bin/env bash
# 无头启动如承 OS 测试虚拟机（qemu monitor socket + SSH 转发 2222）—— 旧入口，保留兼容
# 用法: qemu-start.sh [ISO] [MEM_MB] [PERSIST_IMG]
# 等价于: bash vm.sh --headless [--iso ...] [--mem ...] [--disk ...]
set -euo pipefail
BASE="$(cd "$(dirname "$(readlink -f "$0")")" && pwd)"

case "${1:-}" in
  -h|--help) exec "$BASE/vm.sh" --help ;;
esac

ISO="${1:-$BASE/rucheng-os-1.0-amd64.iso}"
MEM="${2:-4096}"
PERSIST="${3:-}"
ARGS=(--headless --iso "$ISO" --mem "$MEM")
[ -n "$PERSIST" ] && ARGS+=(--disk "$PERSIST")
exec "$BASE/vm.sh" "${ARGS[@]}"
