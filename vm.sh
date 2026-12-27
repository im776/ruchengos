#!/usr/bin/env bash
# 启动如承 OS 虚拟机 —— Live 桌面（不是安装器），KVM + UEFI
#
# 最常用：直接 `bash vm.sh`，弹个窗口，跑的是 rucheng-os-1.0-amd64.iso + persist.img。
#
# 用法:
#   vm.sh                    图形窗口（默认）
#   vm.sh --headless         无头：qemu monitor socket + SSH 转发到 127.0.0.1:2222
#   vm.sh --no-persist       不挂持久化盘（纯内存，改了重启就没）
#   vm.sh --disk FILE        挂别的持久化盘（默认 persist.img）
#   vm.sh --iso FILE         用别的 ISO（比如 rucheng-os-1.0-installer-amd64.iso）
#   vm.sh --gl               virtio-vga-gl 硬件加速 GL（KDE 更顺；宿主没 GL 会起不来）
#   vm.sh --sound            Intel HDA 声卡
#   vm.sh --mem 6144         内存 MB（默认 4096）
#   vm.sh --smp 6            虚拟 CPU 数（默认 4）
#   vm.sh --monitor          无头时顺便开 monitor socket（默认：无头就开）
#
# 账号 rucheng / 密码 rucheng（桌面默认自动登录，sudo 免密）。
# 装系统请用 run-install-vm.sh，不是这个脚本。
set -euo pipefail

BASE="$(cd "$(dirname "$(readlink -f "$0")")" && pwd)"
ISO="$BASE/rucheng-os-1.0-amd64.iso"
DISK="$BASE/persist.img"
MEM=4096
SMP=4
HEADLESS=0
PERSIST=1
GL=0
SOUND=0
SSH_PORT=2222
VMNAME=RUCHENG_OS_VM
SOCK=/tmp/rucheng-qemu.mon
SERIAL=/tmp/rucheng-serial.log

usage() { sed -n '2,19p' "$0"; exit 0; }

while [ $# -gt 0 ]; do
  case "$1" in
    --headless) HEADLESS=1 ;;
    --no-persist) PERSIST=0 ;;
    --disk) shift; DISK="${1:-}" ;;
    --disk=*) DISK="${1#*=}" ;;
    --iso) shift; ISO="${1:-}" ;;
    --iso=*) ISO="${1#*=}" ;;
    --mem) shift; MEM="${1:-4096}" ;;
    --mem=*) MEM="${1#*=}" ;;
    --smp) shift; SMP="${1:-4}" ;;
    --smp=*) SMP="${1#*=}" ;;
    --gl) GL=1 ;;
    --sound) SOUND=1 ;;
    --monitor) : ;;   # 无头模式本来就开 monitor，留着当占位，别报错
    -h|--help) usage ;;
    *) echo "不认识的参数：$1（试试 --help）" >&2; exit 2 ;;
  esac
  shift
done

# ---------- 前置检查 ----------
[ -f "$ISO" ] || {
  echo "找不到 ISO: $ISO" >&2
  echo "  先构建：sudo bash $BASE/build-iso.sh" >&2
  exit 1
}

OVMF_CODE=/usr/share/OVMF/OVMF_CODE_4M.fd
OVMF_VARS=/usr/share/OVMF/OVMF_VARS_4M.fd
if [ ! -f "$OVMF_CODE" ] || [ ! -f "$OVMF_VARS" ]; then
  echo "找不到 OVMF 固件（UEFI 需要）: $OVMF_CODE" >&2
  exit 1
fi

# 任何如承 OS 的 QEMU 在跑都先挡住：它们共用 SSH 端口 2222，还会抢同一块 persist.img
if pgrep -f "qemu-system-x86_64.*RUCHENG" >/dev/null 2>&1; then
  echo "已经有一个如承 OS 虚拟机在跑：" >&2
  pgrep -af "qemu-system-x86_64.*RUCHENG" | sed 's/^/    /' >&2
  echo "  关掉它：pkill -f \"qemu-system-x86_64.*RUCHENG\"" >&2
  exit 1
fi

# KVM：没有就只能用 TCG 软件模拟，慢到没法用，所以要明确警告
KVM_ARGS=()
if [ -e /dev/kvm ] && [ -r /dev/kvm ] && [ -w /dev/kvm ]; then
  KVM_ARGS=(-enable-kvm)
else
  echo "[!] /dev/kvm 用不了（不在 kvm 组？被沙箱挡了？），这次退回 TCG 软件模拟 —— 会非常慢。" >&2
  echo "    检查：ls -l /dev/kvm && id" >&2
fi

DISK_ARGS=()
if [ "$PERSIST" = 1 ]; then
  if [ -f "$DISK" ]; then
    DISK_ARGS=(-drive "file=$DISK,format=raw,if=virtio,cache=writeback")
    echo "持久化盘: $DISK"
  else
    echo "[!] 没找到持久化盘 $DISK —— 这次是纯内存模式，改动重启不保留。" >&2
    echo "    要建一个：sudo bash $BASE/make-persist-img.sh 8" >&2
  fi
fi

VARS_TMP=/tmp/ovmf_vars_rucheng.fd
cp -f "$OVMF_VARS" "$VARS_TMP"
chmod u+w "$VARS_TMP"

# 显卡：默认 bochs VGA（稳）；--gl 换成 virtio-vga-gl（virgl 硬件加速，KDE 明显更顺）
GPU_ARGS=(-vga none -device VGA,vgamem_mb=8)
DISPLAY_ARGS=(-display gtk)
if [ "$GL" = 1 ]; then
  GPU_ARGS=(-vga none -device virtio-vga-gl)
  DISPLAY_ARGS=(-display gtk,gl=on)
fi

AUDIO_ARGS=()
if [ "$SOUND" = 1 ]; then
  AUDIO_ARGS=(-device intel-hda -device hda-duplex)
fi

NET_ARGS=()
if [ "$HEADLESS" = 1 ]; then
  rm -f "$SOCK"
  DISPLAY_ARGS=(-display none)
  NET_ARGS=(-netdev "user,id=n0,hostfwd=tcp:127.0.0.1:${SSH_PORT}-:22" -device e1000,netdev=n0)
  echo "monitor: $SOCK   串口日志: $SERIAL"
  echo "SSH:     ssh -p $SSH_PORT rucheng@127.0.0.1   （密码 rucheng）"
  echo "截图:    python3 $BASE/qemu-shot.py $SOCK /tmp/vm-shot.png"
else
  echo "窗口即将打开（关窗口 = 关机；Ctrl+Alt+G 释放鼠标）"
fi
echo "ISO:     $ISO"
echo "内存/CPU: ${MEM}MB / ${SMP} vCPU$([ "$GL" = 1 ] && echo '，GL=virtio-vga-gl')$([ "$SOUND" = 1 ] && echo '，声卡=on')"

exec qemu-system-x86_64 \
  -name "$VMNAME" \
  "${KVM_ARGS[@]}" -machine q35 -smp "$SMP" -m "$MEM" \
  -drive if=pflash,format=raw,readonly=on,file="$OVMF_CODE" \
  -drive if=pflash,format=raw,file="$VARS_TMP" \
  -cdrom "$ISO" -boot d \
  "${DISK_ARGS[@]}" \
  "${NET_ARGS[@]}" \
  "${GPU_ARGS[@]}" \
  "${AUDIO_ARGS[@]}" \
  "${DISPLAY_ARGS[@]}" \
  $([ "$HEADLESS" = 1 ] && echo "-monitor unix:$SOCK,server,nowait -serial file:$SERIAL") \
  -no-reboot
