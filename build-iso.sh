#!/usr/bin/env bash
# 组装 Rucheng OS 可启动 ISO（BIOS + UEFI），基于 rootfs 的 squashfs
set -euo pipefail
BASE=/home/wangcheng/ruchengos
ROOT="$BASE/rootfs"
ISO="$BASE/iso"
OUT="$BASE/rucheng-os-1.0-amd64.iso"
OUT_INST="$BASE/rucheng-os-1.0-installer-amd64.iso"
LOG="$BASE/build-iso.log"

exec > >(tee -a "$LOG") 2>&1
echo "=== [$(date +%H:%M:%S)] build-iso 开始"

# ---------- 1. 清理 chroot ----------
"$BASE/chroot.sh" bash -c '
apt-get clean
rm -rf /var/lib/apt/lists/* /var/cache/apt/archives/*.deb /var/cache/apt/archives/partial/* /tmp/* /var/tmp/* /root/.bash_history
rm -f /etc/apt/sources.list.d/*.list 2>/dev/null || true
rm -rf /var/lib/dbus/machine-id 2>/dev/null || true
: > /etc/machine-id
rm -f /etc/fstab
' || true
echo "== 生成 initramfs（含 live-boot 钩子）"
"$BASE/chroot.sh" update-initramfs -u -k all
"$BASE/chroot.sh" lsinitramfs /boot/initrd.img-$(ls "$ROOT/boot" | grep -m1 '^vmlinuz-' | sed 's/^vmlinuz-//') | grep -c "scripts/live" || true

# ---------- 2. 卸载伪文件系统 ----------
for d in dev/pts dev proc sys run; do
  if mountpoint -q "$ROOT/$d"; then umount -l "$ROOT/$d" || umount "$ROOT/$d" || true; fi
done
rm -f "$ROOT/etc/resolv.conf" 2>/dev/null || true

# ---------- 3. squashfs ----------
KVER="$(ls "$ROOT/boot" | grep -m1 '^vmlinuz-' | sed 's/^vmlinuz-//')"
echo "== 内核版本: $KVER"
rm -rf "$ISO"
mkdir -p "$ISO/casper" "$ISO/boot/grub" "$ISO/boot/grub/themes/rucheng" "$ISO/boot/grub/fonts"
# GRUB 主题（v3 现代风：hero 调暗背景 + 圆角高亮 + 自定义字体）
cp -a "$BASE/branding/grub/." "$ISO/boot/grub/themes/rucheng/"
cp -a "$BASE/branding/grub/fonts/." "$ISO/boot/grub/fonts/"
rm -f "$ISO/boot/grub/themes/rucheng/grub.cfg.in"

echo "== mksquashfs 打包（xz + BCJ x86，排除文档，较慢）"
# -Xbcj x86：x86 分支转换过滤，体积再小几个点（对 speed 无影响）
# 排除文档但不整棵砍掉 usr/share/doc —— 那里有 rucheng-fluent 的 GPLv3 LICENSE/AUTHORS
# 和 rucheng 的 LICENSE，砍了就没法交代了。只砍真占地方的：
#   usr/share/doc/HTML（KDE 的 57MB HTML 手册）、libboost-* 文档、usr/share/man（13MB）
# -wildcards 才让 -e 认 'libboost-*' 这种写法（不加只认完整路径）
mksquashfs "$ROOT" "$ISO/casper/filesystem.squashfs" \
  -comp xz -Xbcj x86 -noappend -no-duplicates \
  -processors "$(nproc)" -quiet -wildcards \
  -e boot var/cache/apt var/lib/apt/lists lost+found \
     usr/share/doc/HTML 'usr/share/doc/libboost-*' usr/share/man
ls -lh "$ISO/casper/filesystem.squashfs"

cp -a "$ROOT/boot/vmlinuz-$KVER" "$ISO/casper/vmlinuz"
cp -a "$ROOT/boot/initrd.img-$KVER" "$ISO/casper/initrd.img"
du -sx --block-size=1 "$ROOT" | cut -f1 > "$ISO/casper/filesystem.size"

# ---------- 4. 出两个 ISO（同一份 squashfs，只有 grub.cfg 不同） ----------
#   rucheng-os-1.0-amd64.iso            默认进 Live 桌面
#   rucheng-os-1.0-installer-amd64.iso  默认进文本安装器（内核参数 rucheng.install）
build_iso() {  # build_iso <grub.cfg 模板> <输出文件> <卷标>
  local tmpl="$1" out="$2" volid="$3"
  cp -a "$tmpl" "$ISO/boot/grub/grub.cfg"
  echo "== 菜单模板 $(basename "$tmpl")，条目数 $(grep -c '^menuentry' "$ISO/boot/grub/grub.cfg")"
  grub-mkrescue -o "$out" "$ISO" -- -volid "$volid" 2>&1 | tail -3
  ls -lh "$out"
  sha256sum "$out" | tee "$out.sha256"
}

# ---------- 5. 生成 ISO ----------
echo "== [1/2] Live ISO"
build_iso "$BASE/branding/grub/grub.cfg.in" "$OUT" "RUCHENG_OS_1_0"
echo "== [2/2] 安装器 ISO"
build_iso "$BASE/branding/grub/grub-install.cfg.in" "$OUT_INST" "RUCHENG_OS_INSTALL"

echo "=== [$(date +%H:%M:%S)] build-iso 完成"
