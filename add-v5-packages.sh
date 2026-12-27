#!/usr/bin/env bash
# v5 新增的系统包：只装这一批增量（packages.txt 也已同步，整套重装也能得到同样结果）
# 用法: sudo bash add-v5-packages.sh
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")"

PKGS=(
  kdialog            # rucheng-web 首启输入 API Key 的弹窗（之前缺包，一直走 fallback）
  libnotify-bin      # notify-send：持久化余量提醒
  whiptail           # 安装器的文本 TUI（安装器 ISO 里没桌面，只能文本界面）
  squashfs-tools     # unsquashfs：安装器解包 squashfs
  parted             # 安装器分区
  dosfstools         # mkfs.vfat：EFI 系统分区
  grub2-common       # grub-install / update-grub
  grub-pc-bin        # BIOS 启动模块
  grub-efi-amd64-bin # UEFI 启动模块
  efibootmgr         # UEFI 启动项
)

echo "== apt-get update"
./chroot.sh apt-get update
echo "== 安装 v5 增量包：${PKGS[*]}"
./chroot.sh apt-get install -y --no-install-recommends "${PKGS[@]}"
./chroot.sh apt-get clean
./chroot.sh rm -rf /var/lib/apt/lists
echo "== v5 包已装好"
