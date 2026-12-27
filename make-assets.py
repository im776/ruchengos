#!/usr/bin/env python3
"""生成 Rucheng OS 的品牌与集成文件到 stage/（之后整体拷入 chroot）。"""
import json, os, shutil, subprocess, gzip, stat

BASE = "/home/wangcheng/ruchengos"
ROOTFS = os.path.join(BASE, "rootfs")
BRAND = os.path.join(BASE, "branding")
STAGE = os.path.join(BASE, "stage")

# 如承源码仓库的位置。以前写死 /tmp/rucheng —— /tmp 一被清，脚本就先 rmtree 掉 stage/
# 再崩在半路，把已经生成好的 stage 全毁了。所以：优先用源码仓库（有就最新），
# 没有就退回 rootfs 里已经装好的那份（二进制 / web / 配置 / 文档是同一批东西）。
REPO = os.environ.get("RUCHENG_REPO", "/tmp/rucheng")
if os.path.isdir(os.path.join(REPO, "build")) or os.path.isdir(os.path.join(REPO, "web")):
    _SRC = {
        "bin": os.path.join(REPO, "build/rucheng"),
        "web": os.path.join(REPO, "web"),
        "cfg": os.path.join(REPO, "config.example.json"),
        "readme": os.path.join(REPO, "README.md"),
        "license": os.path.join(REPO, "LICENSE"),
        "from": "源码仓库 " + REPO,
    }
else:
    _SRC = {
        "bin": os.path.join(ROOTFS, "opt/rucheng/rucheng"),
        "web": os.path.join(ROOTFS, "opt/rucheng/web"),
        "cfg": os.path.join(ROOTFS, "opt/rucheng/config.example.json"),
        "readme": os.path.join(ROOTFS, "usr/share/doc/rucheng/README.md"),
        "license": os.path.join(ROOTFS, "usr/share/doc/rucheng/LICENSE"),
        "from": "rootfs（%s 不在）" % REPO,
    }
    print("注意：%s 不存在，rucheng 本体改用 rootfs 里已装好的那份" % REPO)
for _k, _p in _SRC.items():
    if _k != "from" and not os.path.exists(_p):
        raise SystemExit("缺文件：%s（既不在源码仓库也不在 rootfs，没法生成 stage）" % _p)
print("rucheng 本体来源：", _SRC["from"])

if os.path.exists(STAGE):
    shutil.rmtree(STAGE)

def put(rel, content, mode=0o644):
    path = os.path.join(STAGE, rel.lstrip("/"))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if isinstance(content, str):
        content = content.encode()
    with open(path, "wb") as f:
        f.write(content)
    os.chmod(path, mode)

def copy(src, rel, mode=None):
    if not os.path.isabs(src):
        src = os.path.join(STAGE, src)
    dst = os.path.join(STAGE, rel.lstrip("/"))
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copy2(src, dst)
    if mode is not None:
        os.chmod(dst, mode)

def rsvg(svg, out, w, h):
    subprocess.run(["rsvg-convert", "-w", str(w), "-h", str(h), svg, "-o", out], check=True)

# ---------- 1. 配色 ----------
cs = open(os.path.join(ROOTFS, "usr/share/color-schemes/BreezeLight.colors"), encoding="utf-8").read()
cs = cs.replace("61,174,233", "31,92,255")
cs = cs.replace("ColorScheme=BreezeLight", "ColorScheme=RuchengOS")
# 改名（保留其他语言翻译行没关系，但主名要换）
lines = []
for line in cs.splitlines():
    if line.startswith("Name=") and "Light" in line:
        line = "Name=Rucheng OS"
    lines.append(line)
cs = "\n".join(lines) + "\n"
# Selection / WM 细节
cs = cs.replace("[Colors:Selection]\nBackgroundNormal=31,92,255",
                "[Colors:Selection]\nBackgroundNormal=31,92,255\nBackgroundAlternate=20,69,214")
cs = cs.replace("activeBackground=227,229,231", "activeBackground=238,243,255")
cs = cs.replace("activeBlend=227,229,231", "activeBlend=238,243,255")
cs = cs.replace("activeForeground=35,38,41", "activeForeground=18,32,66")
put("usr/share/color-schemes/RuchengOS.colors", cs)

# ---------- 2. SDDM 标志 lockup ----------
lockup = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 200" width="640" height="200">
  <rect x="8" y="8" width="184" height="184" rx="44" fill="#ffffff" stroke="#d9e3f7" stroke-width="4"/>
  <g transform="translate(20,22) scale(0.32)">
    <polygon points="130,140 178,98 232,98 232,404 130,404" fill="#1f5cff"/>
    <polygon points="232,98 346,98 420,172 420,244 372,292 232,292" fill="#1f5cff"/>
    <polygon points="232,170 330,170 360,200 360,214 334,240 232,240" fill="#ffffff"/>
    <polygon points="250,292 344,292 412,404 318,404" fill="#1f5cff"/>
    <polygon points="232,98 178,98 130,140 130,170 176,124 232,124" fill="#0f39b3" opacity="0.55"/>
    <polygon points="420,172 420,244 372,292 396,240 396,182" fill="#0f39b3" opacity="0.45"/>
    <polygon points="344,292 412,404 384,404 322,300" fill="#0f39b3" opacity="0.45"/>
  </g>
  <text x="224" y="112" font-family="Noto Sans CJK SC, Noto Sans, sans-serif" font-size="76" font-weight="700" fill="#12235c" letter-spacing="4">如承 OS</text>
  <text x="228" y="160" font-family="Noto Sans, sans-serif" font-size="26" fill="#5a6f96" letter-spacing="6">RUCHENG 1.0</text>
</svg>
"""
lockup_svg = os.path.join(BRAND, "lockup.svg")
open(lockup_svg, "w", encoding="utf-8").write(lockup)
rsvg(lockup_svg, os.path.join(BRAND, "lockup.png"), 640, 200)
rsvg(lockup_svg, os.path.join(BRAND, "lockup@2x.png"), 1280, 400)
put("usr/share/rucheng/lockup.png", open(os.path.join(BRAND, "lockup-light.png"), "rb").read())
put("usr/share/color-schemes/RuchengDark.colors", open(os.path.join(BRAND, "RuchengDark.colors"), "rb").read())
put("usr/share/color-schemes/RuchengLight.colors", open(os.path.join(BRAND, "RuchengLight.colors"), "rb").read())

# ---------- 3. rucheng 程序本体 ----------
copy(_SRC["bin"], "opt/rucheng/rucheng", 0o755)
_html = open(os.path.join(_SRC["web"], "index.html"), encoding="utf-8").read()
if 'rel="icon"' not in _html:
    _link = '<link rel="icon" type="image/x-icon" href="/static/favicon.ico">'
    if "<head>" in _html:
        _html = _html.replace("<head>", "<head>\n" + _link, 1)
    else:
        _html = _link + "\n" + _html
put("opt/rucheng/web/index.html", _html)
copy(_SRC["cfg"], "opt/rucheng/config.example.json", 0o644)
copy(_SRC["readme"], "usr/share/doc/rucheng/README.md", 0o644)
copy(_SRC["license"], "usr/share/doc/rucheng/LICENSE", 0o644)

# ---------- 4. 启动器与 CLI ----------
put("usr/bin/rucheng", """#!/bin/sh
# 如承 Rucheng 命令行入口（C++ Agent 内核）
exec /opt/rucheng/rucheng "$@"
""", 0o755)

put("usr/bin/rucheng-web", """#!/bin/sh
# 如承 Rucheng 图形入口：启动本地 Web UI，并以独立应用窗口（Edge --app）打开
CONF="$HOME/.config/rucheng"
WORK="$HOME/.local/share/rucheng"
mkdir -p "$CONF" "$WORK" "$HOME/.cache"
[ -f "$CONF/config.json" ] || cp /opt/rucheng/config.example.json "$CONF/config.json" 2>/dev/null || true

# 读取本机密钥（首次运行会引导输入）
if [ -f "$CONF/rucheng.env" ]; then
    . "$CONF/rucheng.env"
fi
if [ -z "${DEEPSEEK_API_KEY:-}" ]; then
    if [ -n "${DISPLAY:-}${WAYLAND_DISPLAY:-}" ] && command -v kdialog >/dev/null 2>&1; then
        KEY="$(kdialog --title '如承 Rucheng' --password '请输入 DeepSeek API Key（只保存在本机 ~/.config/rucheng/rucheng.env）')" || exit 1
        if [ -n "$KEY" ]; then
            umask 077
            printf 'export DEEPSEEK_API_KEY=%s\\n' "'$KEY'" > "$CONF/rucheng.env"
            export DEEPSEEK_API_KEY="$KEY"
        else
            exit 1
        fi
    fi
fi

URL="http://127.0.0.1:8787"
# 服务没起就后台拉起（不自动弹浏览器标签页）
if ! curl -fsS --max-time 1 "$URL/api/health" >/dev/null 2>&1; then
    [ -e "$WORK/web" ] || ln -sfn /opt/rucheng/web "$WORK/web"
    ( cd "$WORK" && exec /opt/rucheng/rucheng --config "$CONF/config.json" --web 8787 --no-open ) >>"$HOME/.cache/rucheng-web.log" 2>&1 < /dev/null &
    i=0
    while [ "$i" -lt 40 ]; do
        curl -fsS --max-time 1 "$URL/api/health" >/dev/null 2>&1 && break
        sleep 0.25
        i=$((i+1))
    done
fi

# 用 Edge 的 App 模式打开：无标签栏/地址栏的独立「如承」窗口
for edge in /opt/microsoft/msedge/msedge /usr/bin/microsoft-edge /usr/bin/microsoft-edge-stable; do
    if [ -x "$edge" ]; then
        exec "$edge" --app="$URL" --class=Rucheng --no-first-run
    fi
done
command -v xdg-open >/dev/null 2>&1 && exec xdg-open "$URL"
exec python3 -m webbrowser "$URL"
""", 0o755)

put("usr/bin/rucheng-terminal", """#!/bin/sh
# 如承 Rucheng 终端模式（TUI 对话）
[ -f "$HOME/.config/rucheng/rucheng.env" ] && . "$HOME/.config/rucheng/rucheng.env"
cd "${HOME}" && exec /opt/rucheng/rucheng --config "$HOME/.config/rucheng/config.json" "$@"
""", 0o755)

# ---------- 5. 图标 ----------
for s in (16, 22, 24, 32, 48, 64, 128, 256, 512):
    src = os.path.join(BRAND, f"icons/rucheng-{s}.png")
    put(f"usr/share/icons/hicolor/{s}x{s}/apps/rucheng.png", open(src, "rb").read())
put("usr/share/icons/hicolor/scalable/apps/rucheng.svg", open(os.path.join(BRAND, "rucheng.svg"), "rb").read())
put("usr/share/pixmaps/rucheng.png", open(os.path.join(BRAND, "icons/rucheng-256.png"), "rb").read())
put("usr/share/sddm/faces/rucheng.face.icon", open(os.path.join(BRAND, "icons/rucheng-512.png"), "rb").read(), 0o644)

# ---------- 5b. 自定义图标主题：开始按钮 = 蓝 R ----------
ic_dirs = []
for sz in (16, 22, 24, 32, 48, 64, 128, 256):
    ic_dirs.append(f"places/{sz}")
    png = open(os.path.join(BRAND, f"icons/rucheng-{sz}.png"), "rb").read()
    for nm in ("start-here-kde", "start-here-kde-plasma", "start-here"):
        put(f"usr/share/icons/ruchengos/places/{sz}/{nm}.png", png)
ic_dirs.append("places/scalable")
svg = open(os.path.join(BRAND, "rucheng.svg"), "rb").read()
for nm in ("start-here-kde", "start-here-kde-plasma", "start-here"):
    put(f"usr/share/icons/ruchengos/places/scalable/{nm}.svg", svg)
put("usr/share/icons/ruchengos/index.theme", """[Icon Theme]
Name=Rucheng OS
Comment=Rucheng OS icon theme (Breeze + brand start button)
Inherits=breeze,hicolor
Directories=places/16,places/22,places/24,places/32,places/48,places/64,places/128,places/256,places/scalable

[places/16]
Size=16
Type=Fixed
Context=Places

[places/22]
Size=22
Type=Fixed
Context=Places

[places/24]
Size=24
Type=Fixed
Context=Places

[places/32]
Size=32
Type=Fixed
Context=Places

[places/48]
Size=48
Type=Fixed
Context=Places

[places/64]
Size=64
Type=Fixed
Context=Places

[places/128]
Size=128
Type=Fixed
Context=Places

[places/256]
Size=256
Type=Fixed
Context=Places

[places/scalable]
Size=64
MinSize=16
MaxSize=512
Type=Scalable
Context=Places
""")
# 开始菜单图标名：把 ruucheng 图标也装成 rc 快捷名
put("usr/share/icons/hicolor/256x256/apps/rucheng-os.png", open(os.path.join(BRAND, "icons/rucheng-256.png"), "rb").read())

# 开始按钮（白色镂空 R）装进 hicolor，供 kickoff 的 icon=rucheng-start 解析
for _sz in (16, 22, 24, 32, 48, 64, 128, 256):
    put(f"usr/share/icons/hicolor/{_sz}x{_sz}/apps/rucheng-start.png",
        open(os.path.join(BRAND, f"icons/start-{_sz}.png"), "rb").read())
put("usr/share/icons/hicolor/scalable/apps/rucheng-start.svg",
    open(os.path.join(BRAND, "rucheng-start.svg"), "rb").read())

# ---------- 6. 壁纸包 ----------
put("usr/share/wallpapers/RuchengOS/contents/images/3840x2160.png",
    open(os.path.join(BRAND, "wallpaper-hero.png"), "rb").read())
put("usr/share/wallpapers/RuchengOS/metadata.desktop", """[Desktop Entry]
Name=Rucheng OS
Name[zh_CN]=如承 OS
X-KDE-PluginInfo-Name=RuchengOS
""")

# ---------- 7. 应用入口 ----------
put("usr/share/applications/rucheng.desktop", """[Desktop Entry]
Type=Application
Version=1.0
Name=Rucheng
Name[zh_CN]=如承
GenericName=AI Coding Partner
GenericName[zh_CN]=AI 编程搭档
Comment=Local AI agent (C++ core + web UI)
Comment[zh_CN]=本地 AI 编程搭档（C++ 内核 + Web 界面）
Exec=/usr/bin/rucheng-web
Icon=rucheng
Terminal=false
Categories=Development;Utility;Network;
StartupNotify=true
""")
put("usr/share/applications/rucheng-terminal.desktop", """[Desktop Entry]
Type=Application
Name=Rucheng (Terminal)
Name[zh_CN]=如承（终端）
Comment=Run Rucheng in a terminal
Comment[zh_CN]=在终端里运行如承
Exec=/usr/bin/rucheng-terminal
Icon=rucheng
Terminal=true
Categories=Development;Utility;
""")

# ---------- 8. 首登脚本 ----------
put("usr/libexec/rucheng/first-login.sh", """#!/bin/sh
# 新用户第一次进入桌面：套用 Rucheng OS 全局主题，并把如承放到桌面
MARK="$HOME/.config/rucheng/branded"
[ -f "$MARK" ] && exit 0

# 套用主题（壁纸 / 配色 / 面板布局 / 启动画面）
if command -v plasma-apply-lookandfeel >/dev/null 2>&1; then
    plasma-apply-lookandfeel -a org.rucheng.os.desktop >/dev/null 2>&1 || true
fi
# 刷新应用/图标缓存，让面板固定图标立即显示
kbuildsycoca5 --noincremental >/dev/null 2>&1 || true

# 桌面快捷方式
D="$(xdg-user-dir DESKTOP 2>/dev/null || true)"
[ -n "$D" ] || D="$HOME/Desktop"
mkdir -p "$D"
rm -f "$D/Rucheng.desktop" "$D/如承 Rucheng.desktop" 2>/dev/null
cp -f /usr/share/applications/rucheng.desktop "$D/如承.desktop" 2>/dev/null && chmod +x "$D/如承.desktop"

# 文件管理器「位置」也放一个
mkdir -p "$HOME/.local/share/applications"
cp -f /usr/share/applications/rucheng.desktop "$HOME/.local/share/applications/" 2>/dev/null || true

touch "$MARK"
""", 0o755)

# ---------- 8c. 烘焙 KDE 会话配置（由首登应用主题后的状态抓取） ----------
CAP = os.path.join(BASE, "captured")
for name in ("plasma-org.kde.plasma.desktop-appletsrc", "kdeglobals", "kactivitymanagerdrc",
             "plasmashellrc", "kwinrc", "kscreenlockerrc"):
    copy(os.path.join(CAP, name), "etc/skel/.config/" + name)

# 把 skel kdeglobals 转成浅色方案（RuchengLight），保留字体/图标/布局键
import configparser
try:
    _kg = os.path.join(STAGE, "etc/skel/.config/kdeglobals")
    _sp = configparser.RawConfigParser(interpolation=None)
    _sp.optionxform = str
    _sp.read(os.path.join(BRAND, "RuchengLight.colors"), encoding="utf-8")
    _kp = configparser.RawConfigParser(interpolation=None)
    _kp.optionxform = str
    _kp.read(_kg, encoding="utf-8")
    for _sec in _sp.sections():
        if _sec.startswith("Colors") or _sec == "WM":
            if not _kp.has_section(_sec):
                _kp.add_section(_sec)
            for _k, _v in _sp.items(_sec):
                _kp.set(_sec, _k, _v)
    for _sec in ("KDE", "General", "Icons", "WM"):
        if not _kp.has_section(_sec):
            _kp.add_section(_sec)
    _kp.set("KDE", "ColorScheme", "RuchengLight")
    _kp.set("KDE", "LookAndFeelPackage", "org.rucheng.os.desktop")
    _kp.set("Icons", "Theme", "ruchengos")
    _kp.set("KDE", "widgetStyle", "kvantum")
    with open(_kg, "w", encoding="utf-8") as _f:
        _kp.write(_f, space_around_delimiters=False)
except Exception as _e:
    print("kdeglobals light patch skip:", _e)
# 桌面快捷方式（直接放 skel 的 Desktop，新用户一登录就有）
copy("usr/share/applications/rucheng.desktop", "etc/skel/Desktop/如承.desktop", 0o755)
put("etc/skel/Desktop/此电脑.desktop", """[Desktop Entry]
Type=Application
Name=This PC
Name[zh_CN]=此电脑
Comment=File manager
Comment[zh_CN]=文件管理器
Exec=dolphin
Icon=system-file-manager
Terminal=false
Categories=System;FileManager;
""", 0o755)
put("etc/skel/Desktop/回收站.desktop", """[Desktop Entry]
Type=Application
Name=Trash
Name[zh_CN]=回收站
Comment=Trash
Comment[zh_CN]=回收站
Exec=dolphin trash:/
Icon=user-trash
Terminal=false
Categories=System;FileTools;
""", 0o755)

# ---------- 8b. favicon（rucheng web 的 /favicon.ico） ----------
from PIL import Image
ico_dir = "/tmp/rucheng-ico"
os.makedirs(ico_dir, exist_ok=True)
img = Image.open(os.path.join(BRAND, "icons/rucheng-512.png"))
img.save(os.path.join(ico_dir, "favicon.ico"), sizes=[(16, 16), (32, 32), (48, 48)])
put("opt/rucheng/web/favicon.ico", open(os.path.join(ico_dir, "favicon.ico"), "rb").read())

# ---------- 9. 用户默认配置 ----------
put("etc/skel/.config/rucheng/config.json", open(os.path.join(BRAND, "config.json"), "rb").read())
put("etc/skel/.config/rucheng/rucheng.env.example", """# 写到 ~/.config/rucheng/rucheng.env 生效（首次点桌面图标也会引导输入）
export DEEPSEEK_API_KEY="sk-你的key"
# 也可以给其他服务商用：--provider 见 config.json
""")

# ---------- 10. SDDM ----------
put("etc/sddm.conf.d/10-rucheng.conf", """[Autologin]
User=rucheng
Session=plasma
Relogin=false

[Theme]
Current=rucheng

[General]
HaltCommand=/usr/bin/systemctl poweroff
RebootCommand=/usr/bin/systemctl reboot
""")

# ---------- 11. 系统标识 ----------
put("etc/os-release", """NAME="Rucheng OS"
VERSION="1.0 (Rucheng)"
ID=ruchengos
ID_LIKE=ubuntu
PRETTY_NAME="Rucheng OS 1.0"
VERSION_ID="1.0"
VERSION_CODENAME=noble
UBUNTU_CODENAME=noble
HOME_URL="https://github.com/im776/rucheng"
BUG_REPORT_URL="https://github.com/im776/rucheng/issues"
LOGO=rucheng
""")
put("etc/hostname", "rucheng-os\n")
put("etc/default/locale", """LANG=zh_CN.UTF-8
LANGUAGE=zh_CN:zh:en_US:en
LC_NUMERIC=zh_CN.UTF-8
LC_TIME=zh_CN.UTF-8
LC_MONETARY=zh_CN.UTF-8
LC_PAPER=zh_CN.UTF-8
LC_NAME=zh_CN.UTF-8
LC_ADDRESS=zh_CN.UTF-8
LC_TELEPHONE=zh_CN.UTF-8
LC_MEASUREMENT=zh_CN.UTF-8
LC_IDENTIFICATION=zh_CN.UTF-8
""")
put("etc/issue", """

Rucheng OS 1.0 \\n \\l

""")

# ---------- 8d. 每次登录的主题守护（系统级，也修复旧用户 ~/.config 被覆盖的情况） ----------
put("usr/libexec/rucheng/theme-guard.sh", """#!/bin/sh
# 确保如承的全局主题 / 启动画面 / 配色保持生效（每次登录轻量检查）
C="$HOME/.config"
mkdir -p "$C"
if ! grep -q '^ColorScheme=RuchengLight' "$C/kdeglobals" 2>/dev/null; then
    plasma-apply-colorscheme RuchengLight >/dev/null 2>&1 || true
fi
if ! grep -q '^LookAndFeelPackage=org.rucheng.os.desktop' "$C/kdeglobals" 2>/dev/null; then
    plasma-apply-lookandfeel -a org.rucheng.os.desktop >/dev/null 2>&1 || true
    kbuildsycoca5 --noincremental >/dev/null 2>&1 || true
fi
if ! grep -q '^Theme=org.rucheng.os.desktop' "$C/ksplashrc" 2>/dev/null; then
    printf '[KSplash]\\nEngine=KSplashQML\\nTheme=org.rucheng.os.desktop\\n' > "$C/ksplashrc"
fi
if ! grep -q '^widgetStyle=kvantum' "$C/kdeglobals" 2>/dev/null; then
    kwriteconfig5 --file kdeglobals --group KDE --key widgetStyle kvantum
fi
if ! grep -q '^name=Fluent-round-light' "$C/plasmarc" 2>/dev/null; then
    kwriteconfig5 --file plasmarc --group Theme --key name Fluent-round-light
fi
if ! grep -q '^theme=__aurorae__svg__Fluent-round-light' "$C/kwinrc" 2>/dev/null; then
    kwriteconfig5 --file kwinrc --group org.kde.kdecoration2 --key library org.kde.kwin.aurorae
    kwriteconfig5 --file kwinrc --group org.kde.kdecoration2 --key theme __aurorae__svg__Fluent-round-light
    kwriteconfig5 --file kwinrc --group org.kde.kdecoration2 --key ButtonsOnLeft ""
    kwriteconfig5 --file kwinrc --group org.kde.kdecoration2 --key ButtonsOnRight IAX
    setsid qdbus org.kde.KWin /KWin reconfigure >/dev/null 2>&1 || true
fi
""", 0o755)
put("etc/xdg/autostart/rucheng-theme-guard.desktop", """[Desktop Entry]
Type=Application
Name=Rucheng Theme Guard
Name[zh_CN]=如承主题守护
Exec=/usr/libexec/rucheng/theme-guard.sh
NoDisplay=true
OnlyShowIn=KDE;
X-KDE-autostart-after=panel
""")
put("etc/skel/.config/ksplashrc", """[KSplash]
Engine=KSplashQML
Theme=org.rucheng.os.desktop
""")

# ---------- 12. 开机体验 v3：Plymouth 主题（logo + 点环 spinner） ----------
PLY = os.path.join(BRAND, "plymouth")
put("usr/share/plymouth/themes/rucheng/rucheng.plymouth", open(os.path.join(PLY, "rucheng.plymouth"), "rb").read())
for f in sorted(os.listdir(os.path.join(PLY, "rucheng"))):
    put("usr/share/plymouth/themes/rucheng/" + f, open(os.path.join(PLY, "rucheng", f), "rb").read())
put("etc/plymouth/plymouthd.conf", """[Daemon]
Theme=rucheng
ShowDelay=0
DeviceTimeout=8
""")

# ---------- 13. 窗口装饰（Win11 风格：浅灰圆形按钮 + 深蓝图标） ----------
DECO = "usr/share/kwin/decorations/kwin4_decoration_qml_rucheng/"
put(DECO + "metadata.json", json.dumps({
    "KPackageStructure": "KWin/Decoration",
    "KPlugin": {
        "Authors": [{"Name": "Rucheng OS"}],
        "Description": "Rucheng OS modern window decoration with rounded titlebar buttons",
        "Id": "kwin4_decoration_qml_rucheng",
        "License": "GPL",
        "Name": "Rucheng",
        "Version": "1.0",
    },
    "X-Plasma-MainScript": "ui/main.qml",
}, ensure_ascii=False, indent=4) + "\n")
for f in ("main.qml", "RuchengButton.qml"):
    put(DECO + "contents/ui/" + f, open(os.path.join(BRAND, "decoration", f), "rb").read())

# ---------- 14. 默认浏览器：Microsoft Edge ----------
put("etc/xdg/mimeapps.list", """[Default Applications]
text/html=microsoft-edge.desktop
application/xhtml+xml=microsoft-edge.desktop
x-scheme-handler/http=microsoft-edge.desktop
x-scheme-handler/https=microsoft-edge.desktop
""")
put("etc/skel/.config/mimeapps.list", """[Default Applications]
text/html=microsoft-edge.desktop
application/xhtml+xml=microsoft-edge.desktop
x-scheme-handler/http=microsoft-edge.desktop
x-scheme-handler/https=microsoft-edge.desktop
""")
put("etc/opt/edge/policies/managed/rucheng.json", """{
  "HideFirstRunExperience": true,
  "DefaultBrowserSettingEnabled": false,
  "PromotionalTabsEnabled": false,
  "BrowserSignin": 0,
  "SyncDisabled": true,
  "MetricsReportingEnabled": false,
  "RestoreOnStartup": 5
}
""")

# ---------- 15. 如承助手（常驻 AI 面板 + 任务栏搜索框 + 失败命令修复） ----------
put("usr/bin/rucheng-assistant", open(os.path.join(BRAND, "assistant/rucheng-assistant.py"), "rb").read(), 0o755)
put("usr/bin/rucheng-fix", "#!/bin/sh\n(rucheng-assistant --fix-last >/dev/null 2>&1 &)\n", 0o755)
put("usr/share/rucheng/magnifier.svg", open(os.path.join(BRAND, "magnifier.svg"), "rb").read())
put("etc/rucheng-failtrack.sh", open(os.path.join(BRAND, "assistant/rucheng-failtrack.sh"), "rb").read(), 0o644)
put("usr/share/applications/rucheng-assistant.desktop", """[Desktop Entry]
Type=Application
Version=1.0
Name=Rucheng Assistant
Name[zh_CN]=如承助手
Comment=Resident AI assistant panel
Comment[zh_CN]=常驻 AI 助手（Win10 浅色面板）
Exec=/usr/bin/rucheng-assistant
Icon=rucheng
Terminal=false
Categories=Utility;Development;
StartupNotify=false
""")
_pl = os.path.join(BRAND, "plasmoid")
for _root, _dirs, _files in os.walk(_pl):
    for _f in _files:
        _src = os.path.join(_root, _f)
        put("usr/share/plasma/plasmoids/" + os.path.relpath(_src, _pl), open(_src, "rb").read())

# ---------- 16. Fluent Round 衍生主题（GPLv3，vinceliuice/Fluent-kde）：Aurorae 装饰 / Kvantum / Plasma 桌面主题 ----------
_FL = os.path.join(BRAND, "fluent")
for _root, _dirs, _files in os.walk(_FL):
    for _f in _files:
        _src = os.path.join(_root, _f)
        _rel = os.path.relpath(_src, _FL)
        if _rel.startswith("aurorae/"):
            _dst = "usr/share/" + _rel.replace("aurorae/", "aurorae/themes/", 1)
        else:
            _dst = "usr/share/" + _rel
        put(_dst, open(_src, "rb").read())
put("usr/share/doc/rucheng-fluent/LICENSE", open(os.path.join(BRAND, "fluent-src/LICENSE"), "rb").read())
put("usr/share/doc/rucheng-fluent/AUTHORS", open(os.path.join(BRAND, "fluent-src/AUTHORS"), "rb").read())
put("etc/xdg/Kvantum/kvantum.kvconfig", "[General]\ntheme=Fluent-round\n")
put("etc/skel/.config/Kvantum/kvantum.kvconfig", "[General]\ntheme=Fluent-round\n")
put("etc/skel/.config/plasmarc", "[Theme]\nname=Fluent-round-light\n")
put("etc/skel/.config/kuriikwsfilterrc", "[General]\nDefaultWebShortcut=bing\n")

# ---------- 17. v5：安装器 / 持久化余量提醒 / 关掉 baloo 索引（性能） ----------
put("usr/bin/rucheng-installer", open(os.path.join(BRAND, "installer/rucheng-installer"), "rb").read(), 0o755)
put("usr/share/applications/rucheng-installer.desktop", """[Desktop Entry]
Type=Application
Version=1.0
Name=Install Rucheng OS
Name[zh_CN]=安装如承 OS
GenericName=System Installer
GenericName[zh_CN]=系统安装器
Comment=Install Rucheng OS to a disk (wipes the whole disk)
Comment[zh_CN]=把如承 OS 装到硬盘/U 盘（会清空整块盘）
Exec=konsole --hold -e sudo /usr/bin/rucheng-installer
Icon=rucheng
Terminal=false
Categories=System;
StartupNotify=false
""")
put("usr/libexec/rucheng/persist-guard.sh",
    open(os.path.join(BRAND, "system/persist-guard.sh"), "rb").read(), 0o755)
# 安装器 ISO 的入口：内核参数带 rucheng.install 时，systemd 在 tty1 上起安装器
put("etc/systemd/system/rucheng-installer.service",
    open(os.path.join(BRAND, "system/rucheng-installer.service"), "rb").read())
put("etc/xdg/autostart/rucheng-persist-guard.desktop", """[Desktop Entry]
Type=Application
Name=Rucheng Persistence Guard
Name[zh_CN]=如承持久化余量检查
Exec=/usr/libexec/rucheng/persist-guard.sh
NoDisplay=true
OnlyShowIn=KDE;
X-KDE-autostart-after=panel
""")
# 性能：Live 会话里 baloo 文件索引纯属浪费（登录后会索引整个 $HOME，overlay 上白折腾）。
# 这里在 skel 里禁用，branding.sh 再删掉系统级 autostart。
put("etc/skel/.config/baloofilerc", """[Basic Settings]
Indexing-Enabled=false

[General]
First Run=false
# 仅由如承 OS 关闭（Live 镜像不需要文件索引）
""")

print("stage ready:", STAGE)
