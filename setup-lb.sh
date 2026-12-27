#!/usr/bin/env bash
# 初始化 Rucheng OS 的 live-build 工程
set -euo pipefail
cd /home/wangcheng/ruchengos

lb config noauto \
  --mode ubuntu \
  --distribution noble \
  --architecture amd64 \
  --binary-images iso-hybrid \
  --debian-installer none \
  --archive-areas "main restricted universe multiverse" \
  --mirror-bootstrap https://mirrors.tuna.tsinghua.edu.cn/ubuntu/ \
  --mirror-chroot https://mirrors.tuna.tsinghua.edu.cn/ubuntu/ \
  --mirror-chroot-security https://mirrors.tuna.tsinghua.edu.cn/ubuntu/ \
  --mirror-binary https://mirrors.tuna.tsinghua.edu.cn/ubuntu/ \
  --mirror-binary-security https://mirrors.tuna.tsinghua.edu.cn/ubuntu/ \
  --updates true \
  --security true \
  --bootloaders "syslinux,grub-efi" \
  --linux-flavours generic \
  --bootappend-live "boot=live components quiet splash locales=zh_CN.UTF-8,en_US.UTF-8 keyboard-layouts=us timezone=Asia/Shanghai hostname=rucheng-os username=rucheng" \
  --apt-recommends true \
  --compression xz \
  --iso-application "Rucheng OS 1.0" \
  --iso-publisher "Rucheng OS" \
  --iso-volume "RUCHENG_OS_1_0" \
  --image-name "rucheng-os-1.0-amd64"

mkdir -p config/package-lists config/includes.chroot config/hooks/live config/packages.chroot
echo "lb config done"
