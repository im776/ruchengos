#!/usr/bin/env bash
# 用图形窗口跑「安装器测试」：KVM + UEFI，安装器 ISO 起 tty1 文本安装器 + 一块一次性磁盘
#
# 用法:
#   run-install-vm.sh                        # 从安装器 ISO 启动，装到 /tmp/rucheng-test.img
#   run-install-vm.sh --installed            # 装完之后：只挂那块盘启动，验证它能独立 boot
#   ISO / DISK / MEM 可用环境变量覆盖: ISO=... DISK=... MEM=...
#
# 注意：安装器跑在 tty1（VGA 控制台），无头模式（qemu-start.sh 的 -display none）
#       看不见也敲不到键 —— 所以这里必须 -display gtk。
set -euo pipefail

BASE=/home/wangcheng/ruchengos
ISO="${ISO:-$BASE/rucheng-os-1.0-installer-amd64.iso}"
DISK="${DISK:-/tmp/rucheng-test.img}"
MEM="${MEM:-4096}"
MODE="install"
[ "${1:-}" = "--installed" ] && MODE="installed"

OVMF_CODE=/usr/share/OVMF/OVMF_CODE_4M.fd
OVMF_VARS=/usr/share/OVMF/OVMF_VARS_4M.fd
VARS_TMP=/tmp/ovmf_vars_rucheng_install.fd

[ -f "$OVMF_CODE" ] && [ -f "$OVMF_VARS" ] || { echo "找不到 OVMF: $OVMF_CODE" >&2; exit 1; }

if pgrep -f "qemu-system-x86_64.*RUCHENG_INSTALL_VM" >/dev/null 2>&1; then
  echo "已经有一个安装器虚拟机在跑（先关掉它）" >&2
  exit 1
fi

if [ "$MODE" = "installed" ]; then
  [ -f "$DISK" ] || { echo "没找到装好的磁盘: $DISK" >&2; exit 1; }
  echo "从已装好的磁盘启动: $DISK"
  exec qemu-system-x86_64 \
    -name RUCHENG_INSTALL_VM \
    -enable-kvm -machine q35 -smp 4 -m "$MEM" \
    -drive if=pflash,format=raw,readonly=on,file="$OVMF_CODE" \
    -drive if=pflash,format=raw,file="$VARS_TMP" \
    -drive "file=$DISK,format=raw,if=virtio,cache=writeback" \
    -boot c \
    -netdev user,id=n0 -device e1000,netdev=n0 \
    -vga none -device VGA,vgamem_mb=8 \
    -display gtk \
    -no-reboot
fi

[ -f "$ISO" ] || { echo "没找到安装器 ISO: $ISO" >&2; exit 1; }
if [ ! -f "$DISK" ]; then
  echo "没找到磁盘镜像，生成一个 12G 的稀疏文件: $DISK"
  truncate -s 12G "$DISK"
fi

cp -f "$OVMF_VARS" "$VARS_TMP"
chmod u+w "$VARS_TMP"

echo "ISO : $ISO"
echo "磁盘: $DISK  （安装器会列出 /dev/vda，装它就行）"
echo "装完点重启，QEMU 会退出（-no-reboot），然后用: bash $0 --installed 验证它能独立启动"
exec qemu-system-x86_64 \
  -name RUCHENG_INSTALL_VM \
  -enable-kvm -machine q35 -smp 4 -m "$MEM" \
  -drive if=pflash,format=raw,readonly=on,file="$OVMF_CODE" \
  -drive if=pflash,format=raw,file="$VARS_TMP" \
  -cdrom "$ISO" -boot d \
  -drive "file=$DISK,format=raw,if=virtio,cache=writeback" \
  -netdev user,id=n0 -device e1000,netdev=n0 \
  -vga none -device VGA,vgamem_mb=8 \
  -display gtk \
  -no-reboot
