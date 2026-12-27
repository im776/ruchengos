#!/usr/bin/env python3
"""把 Fluent Round（vinceliuice/Fluent-kde，GPLv3）改造成如承 OS 的浅色主题基底：
- 配色 RuchengLight：FluentLight 换成如承蓝 #2B67FF，标题栏白底深字
- 窗口装饰 Fluent-round-light（Aurorae）：标题左对齐（Win10 感），按钮换成浅灰圆 + 深蓝图标
- Kvantum 控件主题 Fluent-round：强调色改 #2B67FF
- Plasma 桌面主题 Fluent-round-light：按上游 install.sh 的方式拼装，配色用 RuchengLight
输出到 branding/fluent/，随后由 make-assets/branding 安装进 rootfs。
"""
import os
import re
import shutil

BASE = "/home/wangcheng/ruchengos"
SRC = os.path.join(BASE, "branding/fluent-src")
OUT = os.path.join(BASE, "branding/fluent")

ACCENT = "43,103,255"      # #2B67FF 如承蓝
ACCENT_HEX = "#2b67ff"
ACCENT_HEX_UP = "#2B67FF"

CIRCLE = "#e9edf6"
CIRCLE_BORDER = "#cfd6e4"
GLYPH = "#17274c"
CIRCLE_INACTIVE = "#f2f4f8"
GLYPH_INACTIVE = "#8a94a8"
HOVER_BG = "#ffffff"
HOVER_BORDER = "#b9c6de"
PRESS_BG = "#dce3f1"
CLOSE_HOVER = "#e5484d"
CLOSE_PRESS = "#c93a32"


def rmrf(p):
    if os.path.exists(p):
        shutil.rmtree(p)


# ---------------- 1) RuchengLight.colors（基于 FluentLight.colors 改色） ----------------
def build_colorscheme():
    src = open(os.path.join(SRC, "FluentLight.colors"), encoding="utf-8").read()
    s = src.replace("0,120,212", ACCENT)                 # 强调色
    s = s.replace("0, 120, 212", ACCENT)
    s = s.replace("127,195,255", "127,160,255")          # 强调色高光
    s = s.replace("52,118,207", ACCENT)                  # 失焦强调色
    s = s.replace("ColorScheme=FluentLight", "ColorScheme=RuchengLight")
    s = s.replace("Name=FluentLight", "Name=Rucheng OS Light")
    # 标题栏：白底深字（Win10 浅色）
    s = re.sub(r"(?m)^activeBackground=.*$", "activeBackground=252,252,252", s)
    s = re.sub(r"(?m)^activeForeground=.*$", "activeForeground=32,35,40", s)
    s = re.sub(r"(?m)^inactiveBackground=.*$", "inactiveBackground=243,244,246", s)
    s = re.sub(r"(?m)^inactiveForeground=.*$", "inactiveForeground=120,128,140", s)
    open(os.path.join(BASE, "branding/RuchengLight.colors"), "w", encoding="utf-8").write(s)
    print("colorscheme ok")


# ---------------- 2) 圆按钮 SVG（Aurorae，22x22，5 个状态组） ----------------
def btn_svg(kind):
    """kind: close | minimize | maximize | restore"""
    def glyph(stroke):
        if kind == "minimize":
            return ("<path d='M6.8 11 H15.2' fill='none' stroke='%s' stroke-width='1.7' "
                    "stroke-linecap='round'/>" % stroke)
        if kind == "close":
            return ("<path d='M7.1 7.1 L14.9 14.9 M14.9 7.1 L7.1 14.9' fill='none' stroke='%s' "
                    "stroke-width='1.7' stroke-linecap='round'/>" % stroke)
        if kind == "maximize":
            # 对角双角框（与任务栏前版一致）
            return ("<path d='M15.2 9.2 V6.8 H12.8 M6.8 12.8 V15.2 H9.2' fill='none' stroke='%s' "
                    "stroke-width='1.7' stroke-linecap='round' stroke-linejoin='round'/>" % stroke)
        # restore：两个错位方框
        return ("<rect x='6.8' y='8.8' width='6.6' height='6.4' rx='1.2' fill='none' stroke='%s' stroke-width='1.6'/>"
                "<path d='M9.2 6.8 H14.4 a0.8 0.8 0 0 1 0.8 0.8 V13' fill='none' stroke='%s' stroke-width='1.6' stroke-linecap='round'/>"
                % (stroke, stroke))

    def cell(bg, border, stroke, extra=""):
        return (
            "<rect x='0' y='0' width='22' height='22' fill='#000000' opacity='0.001'/>"
            "<circle cx='11' cy='11' r='10' fill='%s'"
            "%s/>%s%s" % (bg, (" stroke='%s' stroke-width='1'" % border) if border else "", glyph(stroke), extra)
        )

    if kind == "close":
        states = [
            ("active-center", cell(CIRCLE, CIRCLE_BORDER, GLYPH)),
            ("hover-center", cell(CLOSE_HOVER, "", "#ffffff")),
            ("pressed-center", cell(CLOSE_PRESS, "", "#ffffff")),
            ("inactive-center", cell(CIRCLE_INACTIVE, "#e2e7f0", GLYPH_INACTIVE)),
            ("deactivated-center", cell(CIRCLE_INACTIVE, "#e2e7f0", GLYPH_INACTIVE)),
        ]
    else:
        states = [
            ("active-center", cell(CIRCLE, CIRCLE_BORDER, GLYPH)),
            ("hover-center", cell(HOVER_BG, HOVER_BORDER, GLYPH)),
            ("pressed-center", cell(PRESS_BG, CIRCLE_BORDER, GLYPH)),
            ("inactive-center", cell(CIRCLE_INACTIVE, "#e2e7f0", GLYPH_INACTIVE)),
            ("deactivated-center", cell(CIRCLE_INACTIVE, "#e2e7f0", GLYPH_INACTIVE)),
        ]
    parts = ['<svg width="22" height="22" version="1.1" xmlns="http://www.w3.org/2000/svg">']
    for idx, (gid, content) in enumerate(states):
        parts.append("<g id='%s'><g transform='translate(%d,0)'>%s</g></g>" % (gid, idx * 23, content))
    parts.append("</svg>")
    return "\n".join(parts)


def build_aurorae():
    dst = os.path.join(OUT, "aurorae/Fluent-round-light")
    rmrf(dst)
    shutil.copytree(os.path.join(SRC, "aurorae/Fluent-round-light"), dst)
    # rc：标题左对齐（Win10 感），按钮间距收紧
    rc = os.path.join(dst, "Fluent-round-lightrc")
    d = open(rc, encoding="utf-8").read()
    d = re.sub(r"(?m)^TitleAlignment=.*$", "TitleAlignment=Left", d)
    d = re.sub(r"(?m)^ButtonSpacing=.*$", "ButtonSpacing=8", d)
    open(rc, "w", encoding="utf-8").write(d)
    # 圆按钮
    for kind in ("close", "minimize", "maximize", "restore"):
        open(os.path.join(dst, kind + ".svg"), "w", encoding="utf-8").write(btn_svg(kind))
    print("aurorae ok")


# ---------------- 3) Kvantum：强调色改成如承蓝 ----------------
def build_kvantum():
    dst = os.path.join(OUT, "Kvantum/Fluent-round")
    rmrf(dst)
    shutil.copytree(os.path.join(SRC, "Kvantum/Fluent-round"), dst)
    for name in os.listdir(dst):
        if name.endswith(".svg") and "Dark" not in name:
            p = os.path.join(dst, name)
            d = open(p, encoding="utf-8").read()
            d = d.replace("#0078d4", ACCENT_HEX).replace("#0078D4", ACCENT_HEX_UP)
            open(p, "w", encoding="utf-8").write(d)
    # 只保留浅色 Kvantum 主题（Fluent-round），深色清掉
    for f in ("Fluent-roundDark.kvconfig", "Fluent-roundDark.svg"):
        try:
            os.remove(os.path.join(dst, f))
        except OSError:
            pass
    print("kvantum ok")


# ---------------- 4) Plasma 桌面主题 Fluent-round-light（按上游 install.sh 拼装） ----------------
def build_desktoptheme():
    srcbase = os.path.join(SRC, "plasma/desktoptheme/Fluent-round")
    srclight = os.path.join(SRC, "plasma/desktoptheme/Fluent-round-light")
    dst = os.path.join(OUT, "plasma/desktoptheme/Fluent-round-light")
    rmrf(dst)
    shutil.copytree(srcbase, dst)
    for sub in ("dialogs", "widgets", "translucent"):
        s = os.path.join(srclight, sub)
        if not os.path.isdir(s):
            continue
        for root, _d, files in os.walk(s):
            rel = os.path.relpath(root, srclight)
            os.makedirs(os.path.join(dst, rel), exist_ok=True)
            for f in files:
                shutil.copy2(os.path.join(root, f), os.path.join(dst, rel, f))
    md = os.path.join(dst, "metadata.desktop")
    d = open(md, encoding="utf-8").read()
    d = re.sub(r"(?m)^Name=.*$", "Name=Fluent-round-light", d)
    open(md, "w", encoding="utf-8").write(d)
    # 主题配色跟 RuchengLight 一致
    shutil.copyfile(os.path.join(BASE, "branding/RuchengLight.colors"), os.path.join(dst, "colors"))
    print("desktoptheme ok")


def main():
    rmrf(OUT)
    build_colorscheme()
    build_aurorae()
    build_kvantum()
    build_desktoptheme()
    print("fluent assets ready:", OUT)


if __name__ == "__main__":
    main()
