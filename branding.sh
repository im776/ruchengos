#!/usr/bin/env bash
# 把 stage/ 的品牌与集成文件装进 rootfs，并生成 KDE 主题 / SDDM 主题（v2：深色 Win10 风格）
set -euo pipefail
ROOT=/home/wangcheng/ruchengos/rootfs
STAGE=/home/wangcheng/ruchengos/stage
BRAND=/home/wangcheng/ruchengos/branding

# 1) 直接覆盖的文件
rm -rf "$ROOT/usr/share/plymouth/themes/rucheng"
cp -a "$STAGE/." "$ROOT/"
chown -R root:root "$ROOT/opt" "$ROOT/usr/bin/rucheng" "$ROOT/usr/bin/rucheng-web" "$ROOT/usr/bin/rucheng-terminal" \
  "$ROOT/usr/libexec/rucheng" "$ROOT/usr/share/rucheng" "$ROOT/usr/share/applications" "$ROOT/usr/share/wallpapers" \
  "$ROOT/usr/share/color-schemes" "$ROOT/usr/share/doc/rucheng" "$ROOT/usr/share/pixmaps" \
  "$ROOT/usr/share/sddm" "$ROOT/usr/share/icons" "$ROOT/usr/share/rucheng"
chmod 644 "$ROOT/usr/share/wallpapers/RuchengOS/metadata.desktop" 2>/dev/null || true

# 2) 全局主题包 org.rucheng.os.desktop（基于 Breeze 复制改造）
LNF="$ROOT/usr/share/plasma/look-and-feel"
rm -rf "$LNF/org.rucheng.os.desktop"
cp -a "$LNF/org.kde.breeze.desktop" "$LNF/org.rucheng.os.desktop"

python3 - "$ROOT" "$BRAND" <<'PY'
import gzip, json, os, sys
root, brand = sys.argv[1], sys.argv[2]
lnf = os.path.join(root, "usr/share/plasma/look-and-feel/org.rucheng.os.desktop")

mpath = os.path.join(lnf, "metadata.json")
meta = json.load(open(mpath, encoding="utf-8"))
k = meta.setdefault("KPlugin", {})
k["Name"] = "Rucheng OS"
k["Name[zh_CN]"] = "如承 OS"
k["Description"] = "Light Win10/Fluent-style theme for Rucheng OS"
k["Description[zh_CN]"] = "如承 OS 浅色 Win10/Fluent 风格主题"
if "Id" in k:
    k["Id"] = "org.rucheng.os.desktop"
json.dump(meta, open(mpath, "w", encoding="utf-8"), ensure_ascii=False, indent=2)

# defaults：深色配色 + 深色图标主题 + hero 壁纸 + 启动画面
dpath = os.path.join(lnf, "contents/defaults")
d = open(dpath, encoding="utf-8").read()
d = d.replace("ColorScheme=BreezeLight", "ColorScheme=RuchengLight")
d = d.replace("ColorScheme=BreezeDark", "ColorScheme=RuchengLight")
d = d.replace("[kwinrc][org.kde.kdecoration2]\nlibrary=org.kde.breeze\ntheme=Breeze", "[kwinrc][org.kde.kdecoration2]\nlibrary=org.kde.kwin.aurorae\ntheme=__aurorae__svg__Fluent-round-light\nButtonsOnLeft=\nButtonsOnRight=IAX")
d = d.replace("[kdeglobals][KDE]\nwidgetStyle=Breeze", "[kdeglobals][KDE]\nwidgetStyle=kvantum")
d = d.replace("[plasmarc][Theme]\nname=default", "[plasmarc][Theme]\nname=Fluent-round-light")
d = d.replace("[kdeglobals][Icons]\nTheme=breeze\n", "[kdeglobals][Icons]\nTheme=ruchengos\n")
if "Theme=ruchengos" not in d:
    d = d.replace("[kdeglobals][Icons]\nTheme=breeze\n", "[kdeglobals][Icons]\nTheme=ruchengos\n")
    if "Theme=ruchengos" not in d:
        d = d.rstrip() + "\n\n[kdeglobals][Icons]\nTheme=ruchengos\n"
d = d.replace("[Wallpaper]\nImage=Next",
              "[Wallpaper]\nImage=/usr/share/wallpapers/RuchengOS/contents/images/3840x2160.png")
d = d.replace("Theme=org.kde.Breeze", "Theme=org.rucheng.os.desktop")
open(dpath, "w", encoding="utf-8").write(d)

# 启动画面：深空蓝底 + 棱角 R；右下角改为「如承 OS」+ 白色 R 标记（去掉 KDE/Plasma 字样与 logo）
spath = os.path.join(lnf, "contents/splash/Splash.qml")
splash_qml = r"""import QtQuick 2.15
import QtQuick.Window 2.15

// 如承 OS 启动闪屏（精简版）：与 Plymouth 一致的深空蓝底 + 白色 R + 点环，无文字/角标
Rectangle {
    id: root
    width: Screen.width
    height: Screen.height
    gradient: Gradient {
        GradientStop { position: 0.0; color: "#0a1226" }
        GradientStop { position: 0.7; color: "#050b1a" }
        GradientStop { position: 1.0; color: "#030616" }
    }

    property int frame: 1
    readonly property string plyDir: "/usr/share/plymouth/themes/rucheng/"

    Image {
        id: logo
        anchors.horizontalCenter: parent.horizontalCenter
        y: Math.round(parent.height * 0.28)
        width: Math.round(parent.height * 0.72)
        height: width * 0.328
        sourceSize.width: width
        sourceSize.height: height
        fillMode: Image.PreserveAspectFit
        source: plyDir + "watermark.png"
        smooth: true
    }

    Image {
        id: spinner
        anchors.horizontalCenter: parent.horizontalCenter
        y: logo.y + logo.height + Math.round(parent.height * 0.045)
        width: Math.round(parent.height * 0.15)
        height: width
        sourceSize.width: width
        sourceSize.height: height
        source: plyDir + "throbber-0001.png"
        smooth: true
    }

    Timer {
        interval: 60
        repeat: true
        running: true
        onTriggered: {
            root.frame = root.frame % 24 + 1
            spinner.source = root.plyDir + "throbber-" + ("0000" + root.frame).slice(-4) + ".png"
        }
    }
}
"""
open(spath, "w", encoding="utf-8").write(splash_qml)
PY

# 3) 桌面布局脚本（Win10 风格：左对齐开始按钮 + 固定应用 + 右侧托盘/时钟/显示桌面）
cat > "$LNF/org.rucheng.os.desktop/contents/layouts/org.kde.plasma.desktop-layout.js" <<'EOF'
// Rucheng OS 桌面布局 v2
var panel = new Panel
var panelScreen = panel.screen
panel.height = 2 * Math.floor(gridUnit * 2.5 / 2)

var kickoff = panel.addWidget("org.kde.plasma.kickoff")
kickoff.currentConfigGroup = ["General"]
kickoff.writeConfig("icon", "rucheng-start")
kickoff.currentConfigGroup = ["Shortcuts"]
kickoff.writeConfig("global", "Alt+F1")

var assistant = panel.addWidget("org.rucheng.assistant")

var tasks = panel.addWidget("org.kde.plasma.icontasks")
tasks.currentConfigGroup = ["General"]
tasks.writeConfig("launchers", "applications:rucheng.desktop,applications:microsoft-edge.desktop,applications:org.kde.dolphin.desktop,applications:org.kde.konsole.desktop,applications:org.kde.kate.desktop,applications:systemsettings.desktop")

panel.addWidget("org.kde.plasma.marginsseparator")
panel.addWidget("org.kde.plasma.systemtray")
panel.addWidget("org.kde.plasma.digitalclock")
panel.addWidget("org.kde.plasma.showdesktop")

var desktopsArray = desktopsForActivity(currentActivity());
for (var j = 0; j < desktopsArray.length; j++) {
    var desktop = desktopsArray[j];
    desktop.wallpaperPlugin = "org.kde.image";
    desktop.currentConfigGroup = ["Wallpaper", "org.kde.image", "General"];
    desktop.writeConfig("Image", "/usr/share/wallpapers/RuchengOS/contents/images/3840x2160.png");
}
EOF
rsvg-convert -w 600 -h 338 "$BRAND/wallpaper-hero.svg" -o "$LNF/org.rucheng.os.desktop/preview.png"

# 4) SDDM 主题
SDDM="$ROOT/usr/share/sddm/themes"
rm -rf "$SDDM/rucheng"
cp -a "$SDDM/breeze" "$SDDM/rucheng"
cat > "$SDDM/rucheng/theme.conf" <<'EOF'
[General]
showlogo=shown
logo=/usr/share/rucheng/lockup.png
type=image
color=#2b67ff
fontSize=10
background=/usr/share/wallpapers/RuchengOS/contents/images/3840x2160.png
needsFullUserModel=false
EOF
sed -i 's/^Name=Breeze$/Name=Rucheng OS/; s/^Name\[zh_CN\].*$/Name[zh_CN]=如承 OS/; s/^Description=Breeze$/Description=Rucheng OS/; s/^Theme-Id=breeze$/Theme-Id=rucheng/' "$SDDM/rucheng/metadata.desktop"

# 5) 用户默认配置补充：kwallet 关闭、屏保不自动锁
mkdir -p "$ROOT/etc/skel/.config"
cat > "$ROOT/etc/skel/.config/kwalletrc" <<'EOF'
[Wallet]
Enabled=false
EOF
cat > "$ROOT/etc/skel/.config/kscreenlockerrc" <<'EOF'
[Daemon]
Autolock=false
LockOnResume=false
Timeout=0
EOF
rm -f "$ROOT/etc/skel/.config/autostart/rucheng-first-login.desktop" 2>/dev/null || true
chmod 755 "$ROOT/usr/libexec/rucheng/theme-guard.sh" 2>/dev/null || true
chown -R root:root "$ROOT/etc/skel"

# 7) plymouth 默认主题注册（initramfs 钩子靠 default.plymouth alternative 找主题）
update-alternatives --install /usr/share/plymouth/themes/default.plymouth default.plymouth /usr/share/plymouth/themes/rucheng/rucheng.plymouth 200 >/dev/null 2>&1 || true
update-alternatives --set default.plymouth /usr/share/plymouth/themes/rucheng/rucheng.plymouth >/dev/null 2>&1 || true

# 6) locale 生成 + 图标缓存
./chroot.sh locale-gen zh_CN.UTF-8 en_US.UTF-8 >/dev/null
chmod 644 "$ROOT/usr/share/sddm/faces/rucheng.face.icon" 2>/dev/null || true
# 8) 终端失败命令记录钩子（供如承助手「一键修复」）
grep -q "rucheng-failtrack" "$ROOT/etc/bash.bashrc" 2>/dev/null || \
  echo '[ -f /etc/rucheng-failtrack.sh ] && . /etc/rucheng-failtrack.sh' >> "$ROOT/etc/bash.bashrc"
chmod 755 "$ROOT/usr/bin/rucheng-assistant" "$ROOT/usr/bin/rucheng-fix" 2>/dev/null || true
chmod 644 "$ROOT/etc/rucheng-failtrack.sh" 2>/dev/null || true
chown -R root:root "$ROOT/usr/share/aurorae" "$ROOT/usr/share/Kvantum" "$ROOT/usr/share/plasma/desktoptheme/Fluent-round-light" "$ROOT/usr/share/doc/rucheng-fluent" "$ROOT/etc/xdg/Kvantum" "$ROOT/usr/share/plasma/plasmoids/org.rucheng.assistant" "$ROOT/usr/bin/rucheng-assistant" "$ROOT/usr/bin/rucheng-fix" "$ROOT/etc/rucheng-failtrack.sh" 2>/dev/null || true
# 9) v5 性能：关掉 Live 上没意义的东西
# baloo 文件索引：登录后会索引整个 $HOME，live 的 overlay 上纯属浪费
rm -f "$ROOT/etc/xdg/autostart/baloo_file.desktop"
# 这些 timer 在 live 上没有意义：apt 每日任务（live 没有持久 /var/lib/apt）、
# motd-news（联网抓公告）、e2scrub_all（LVM 快照检查）、fstrim、dpkg-db-backup
for t in apt-daily.timer apt-daily-upgrade.timer motd-news.timer \
         e2scrub_all.timer fstrim.timer dpkg-db-backup.timer; do
  rm -f "$ROOT/etc/systemd/system/timers.target.wants/$t"
done

# 10) v5 新脚本权限
chmod 755 "$ROOT/usr/bin/rucheng-installer" "$ROOT/usr/libexec/rucheng/persist-guard.sh" 2>/dev/null || true
chown -R root:root "$ROOT/usr/bin/rucheng-installer" "$ROOT/usr/libexec/rucheng" \
  "$ROOT/usr/share/applications/rucheng-installer.desktop" \
  "$ROOT/etc/xdg/autostart/rucheng-persist-guard.desktop" \
  "$ROOT/etc/skel/.config/baloofilerc" "$ROOT/etc/systemd/system/rucheng-installer.service" 2>/dev/null || true

# 11) 启用安装器单元。它被 ConditionKernelCommandLine=rucheng.install 守着，
#     没这个内核参数就永远不会启动（装好的系统里也是 enable 状态，安全）。
mkdir -p "$ROOT/etc/systemd/system/multi-user.target.wants"
ln -sfn /etc/systemd/system/rucheng-installer.service \
  "$ROOT/etc/systemd/system/multi-user.target.wants/rucheng-installer.service"
echo "branding v5 installed into rootfs"
