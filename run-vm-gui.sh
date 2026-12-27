#!/usr/bin/env bash
# 图形窗口启动如承 OS 虚拟机（Live 桌面）—— 旧入口，保留兼容
# 等价于: bash vm.sh      （参数也照传，见 vm.sh --help）
set -euo pipefail
exec "$(cd "$(dirname "$(readlink -f "$0")")" && pwd)/vm.sh" "$@"
