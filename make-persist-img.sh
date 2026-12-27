#!/usr/bin/env bash
# 创建/重建 VM 用的持久化盘（ext4，卷标 casper-rw，casper 会自动识别）
# 用法: make-persist-img.sh [大小GB，默认 8] [输出文件，默认 ~/ruchengos/persist.img]
set -euo pipefail
SIZE_GB="${1:-8}"
OUT="${2:-/home/wangcheng/ruchengos/persist.img}"
if [ -f "$OUT" ]; then
  echo "已存在: $OUT（如需重建请先手动删除）"
  exit 0
fi
truncate -s "${SIZE_GB}G" "$OUT"
# 稀疏文件直接建 ext4，无需 loop 挂载
sudo /usr/sbin/mke2fs -F -q -L casper-rw -t ext4 "$OUT"
echo "已创建持久化盘: $OUT（${SIZE_GB}G，ext4，卷标 casper-rw）"
