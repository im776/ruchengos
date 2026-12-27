#!/usr/bin/env bash
# 进入 Rucheng OS 构建 chroot：挂载伪文件系统并执行命令
# 用法: sudo ./chroot.sh <command...>
set -euo pipefail
ROOT=/home/wangcheng/ruchengos/rootfs
for d in proc sys dev dev/pts run; do
  mkdir -p "$ROOT/$d"
  mountpoint -q "$ROOT/$d" || mount --bind "/$d" "$ROOT/$d"
done
cp -f /etc/resolv.conf "$ROOT/etc/resolv.conf"
exec chroot "$ROOT" /usr/bin/env -i \
  HOME=/root TERM=xterm PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin \
  DEBIAN_FRONTEND=noninteractive LC_ALL=C \
  "$@"
