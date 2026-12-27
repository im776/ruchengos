#!/usr/bin/env bash
# 第三轮打磨：中文输入法、DNS 回退、live 密码、缓存刷新
set -euo pipefail
cd /home/wangcheng/ruchengos
ROOT=/home/wangcheng/ruchengos/rootfs

echo "== 安装 fcitx5 中文输入法"
./chroot.sh apt-get update -qq
./chroot.sh apt-get install -y --no-install-recommends -qq \
  fcitx5 fcitx5-chinese-addons fcitx5-frontend-qt5 fcitx5-frontend-gtk3 fcitx5-configtool >/dev/null

# DNS 回退 + NetworkManager 自己写 resolv.conf
printf 'nameserver 223.5.5.5\nnameserver 1.1.1.1\n' > "$ROOT/etc/resolv.conf"
mkdir -p "$ROOT/etc/NetworkManager/conf.d"
printf '[main]\ndns=default\n' > "$ROOT/etc/NetworkManager/conf.d/20-rucheng-dns.conf"

# 输入法环境变量
cat >> "$ROOT/etc/environment" <<'EOF'
GTK_IM_MODULE=fcitx
QT_IM_MODULE=fcitx
XMODIFIERS=@im=fcitx
SDL_IM_MODULE=fcitx
EOF

# 默认启用拼音
mkdir -p "$ROOT/etc/skel/.config/fcitx5/conf"
cat > "$ROOT/etc/skel/.config/fcitx5/profile" <<'EOF'
[Groups/0]
# 组名称
Name=Default
# 组名称对应的显示名称
# 布局
Default Layout=us
# 默认输入法
DefaultIM=pinyin

[Groups/0/Items/0]
# 名称
Name=keyboard-us
# 布局
Layout=

[Groups/0/Items/1]
# 名称
Name=pinyin
# 布局
Layout=

[GroupOrder]
0=Default
EOF
cat > "$ROOT/etc/skel/.config/fcitx5/conf/classicui.conf" <<'EOF'
Vertical Candidate List=False
UseInputMethodLanguageToDisplayText=True
PerScreenDPI=True
Font="Noto Sans CJK SC 10"
EOF
# fcitx5 开机自启（Plasma 下 XDG autostart 生效）
if [ -f "$ROOT/usr/share/applications/org.fcitx.Fcitx5.desktop" ]; then
  mkdir -p "$ROOT/etc/skel/.config/autostart"
  cp "$ROOT/usr/share/applications/org.fcitx.Fcitx5.desktop" "$ROOT/etc/skel/.config/autostart/"
fi

# live 用户密码统一为 rucheng
HASH="$(env -u LD_LIBRARY_PATH openssl passwd -6 rucheng)"
python3 - "$HASH" <<'PY'
import sys, re
h = sys.argv[1]
p = "/home/wangcheng/ruchengos/rootfs/usr/share/initramfs-tools/scripts/casper-bottom/25adduser"
s = open(p).read()
s = re.sub(r"db_set passwd/user-password-crypted '[^']*'",
           "db_set passwd/user-password-crypted '%s'" % h, s)
open(p, "w").write(s)
print("password hash updated:", h[:20], "...")
PY

# 图标缓存 + 桌面数据库
./chroot.sh gtk-update-icon-cache -f /usr/share/icons/hicolor >/dev/null 2>&1 || true
./chroot.sh update-desktop-database /usr/share/applications >/dev/null 2>&1 || true

echo "== round3 done"
