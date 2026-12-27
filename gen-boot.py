#!/usr/bin/env python3
"""生成 v3 开机体验素材：Plymouth 主题（logo+点环 spinner）、GRUB 主题背景。"""
import os, subprocess, math
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

BASE = "/home/wangcheng/ruchengos"
BRAND = os.path.join(BASE, "branding")
PLY = os.path.join(BRAND, "plymouth", "rucheng")
GRUB = os.path.join(BRAND, "grub")
os.makedirs(PLY, exist_ok=True)
os.makedirs(GRUB, exist_ok=True)

def rsvg(svg_path, out, w, h):
    subprocess.run(["rsvg-convert", "-w", str(w), "-h", str(h), svg_path, "-o", out], check=True)

# ---------- 1) Plymouth 启动 logo（仅白色 R + 蓝色辉光；精简：不带文字） ----------
logo_svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 210" width="640" height="210">
  <defs>
    <linearGradient id="wg" x1="0.1" y1="0" x2="0.9" y2="1">
      <stop offset="0" stop-color="#ffffff"/>
      <stop offset="1" stop-color="#c9dbff"/>
    </linearGradient>
    <linearGradient id="wf" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#9fbcff" stop-opacity="0.9"/>
      <stop offset="1" stop-color="#6f95e8" stop-opacity="0.9"/>
    </linearGradient>
    <radialGradient id="glow" cx="0.5" cy="0.5" r="0.5">
      <stop offset="0" stop-color="#3a78ff" stop-opacity="0.55"/>
      <stop offset="0.6" stop-color="#2a5bff" stop-opacity="0.16"/>
      <stop offset="1" stop-color="#0a1a44" stop-opacity="0"/>
    </radialGradient>
    <filter id="blur" x="-40%" y="-40%" width="180%" height="180%">
      <feGaussianBlur stdDeviation="10"/>
    </filter>
    <mask id="cut">
      <rect x="0" y="0" width="640" height="512" fill="#ffffff"/>
      <polygon points="232,170 330,170 360,200 360,214 334,240 232,240" fill="#000000"/>
    </mask>
  </defs>
  <ellipse cx="320" cy="104" rx="210" ry="86" fill="url(#glow)"/>

  <g transform="translate(320,105) scale(0.47) translate(-274,-251)">
    <g mask="url(#cut)">
      <g fill="#3a78ff" filter="url(#blur)" opacity="0.6" transform="translate(0,8)">
        <polygon points="128,146 178,98 232,98 232,404 128,404"/>
        <polygon points="232,98 346,98 420,172 420,244 372,292 232,292"/>
        <polygon points="250,292 344,292 412,404 318,404"/>
      </g>
      <polygon points="128,146 178,98 232,98 232,404 128,404" fill="url(#wg)"/>
      <polygon points="232,98 346,98 420,172 420,244 372,292 232,292" fill="url(#wg)"/>
      <polygon points="250,292 344,292 412,404 318,404" fill="url(#wg)"/>
      <polygon points="232,98 178,98 128,146 128,178 176,128 232,128" fill="url(#wf)" opacity="0.55"/>
      <polygon points="420,172 420,244 372,292 398,238 398,184" fill="url(#wf)" opacity="0.5"/>
      <polygon points="344,292 412,404 382,404 320,302" fill="url(#wf)" opacity="0.45"/>
    </g>
  </g>
</svg>
"""
logo_svg_path = os.path.join(PLY, "logo.svg")
open(logo_svg_path, "w", encoding="utf-8").write(logo_svg)
rsvg(logo_svg_path, os.path.join(PLY, "logo.png"), 640, 210)

# ---------- 2) 点环 spinner（24 帧，160x160，白色偏蓝，透明度拖尾） ----------
S = 160          # 输出尺寸
SS = 4           # 超采样
N_DOTS = 10
RADIUS = 46      # 点环半径
DOT_R = 8
FRAMES = 24
frames_dir = PLY
os.makedirs(frames_dir, exist_ok=True)
for fi in range(FRAMES):
    big = Image.new("RGBA", (S * SS, S * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(big)
    cx = cy = S * SS / 2
    for k in range(N_DOTS):
        ang = (k / N_DOTS) * 2 * math.pi
        # 头部位置随帧旋转
        head = (fi / FRAMES) * 2 * math.pi
        rel = (ang - head) % (2 * math.pi)
        # rel 越小越亮（头部最亮，尾部渐隐）
        t = rel / (2 * math.pi)
        alpha = int(255 * max(0.0, 1.0 - t * 1.15))
        x = cx + RADIUS * SS * math.cos(ang)
        y = cy + RADIUS * SS * math.sin(ang)
        r = DOT_R * SS
        col = (214, 228, 255, alpha)
        d.ellipse([x - r, y - r, x + r, y + r], fill=col)
    small = big.resize((S, S), Image.LANCZOS)
    small.save(os.path.join(frames_dir, "throbber-%04d.png" % (fi + 1)))

import shutil
shutil.copyfile(os.path.join(PLY, "logo.png"), os.path.join(PLY, "watermark.png"))
print("logo + spinner frames done:", FRAMES)

# ---------- 2b) GRUB 字体（DejaVu，含拉丁字符） ----------
fonts_dir = os.path.join(GRUB, "fonts")
os.makedirs(fonts_dir, exist_ok=True)
_dv = "/usr/share/fonts/truetype/dejavu/"
for out, src, size, bold in [
    ("item.pf2", "DejaVuSans.ttf", 22, False),
    ("item-big.pf2", "DejaVuSans.ttf", 20, False),
    ("title.pf2", "DejaVuSans-Bold.ttf", 36, False),
    ("small.pf2", "DejaVuSans.ttf", 14, False),
]:
    cmd = ["grub-mkfont", "-s", str(size), "-o", os.path.join(fonts_dir, out), _dv + src]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
print("grub fonts done")

# ---------- 3) GRUB 主题背景（hero 壁纸调暗做底，方便白字菜单） ----------
hero = Image.open(os.path.join(BRAND, "wallpaper-hero.png")).convert("RGB").resize((1920, 1080), Image.LANCZOS)
hero = ImageEnhance.Brightness(hero).enhance(0.42)
hero = ImageEnhance.Color(hero).enhance(0.88)
# 左侧加一层暗幕，菜单文字更清晰
overlay = Image.new("RGBA", hero.size, (0, 0, 0, 0))
od = ImageDraw.Draw(overlay)
for x in range(900):
    a = int(150 * (1 - x / 900))
    od.line([(x, 0), (x, 1080)], fill=(3, 8, 20, a))
overlay = overlay.filter(ImageFilter.GaussianBlur(40))
hero = Image.alpha_composite(hero.convert("RGBA"), overlay).convert("RGB")
hero.save(os.path.join(GRUB, "background.png"))

# GRUB 选中条 & 菜单图标（可选 PNG）
sel = Image.new("RGBA", (600, 56), (0, 0, 0, 0))
sd = ImageDraw.Draw(sel)
sd.rounded_rectangle([0, 0, 599, 55], radius=12, fill=(43, 103, 255, 70), outline=(91, 149, 255, 200), width=2)
sel.save(os.path.join(GRUB, "select.png"))
print("grub bg done")

# ---------- 4) GRUB 待机画面（隐藏菜单时显示：hero 壁纸 + 按键提示） ----------
# grub.cfg 用 timeout_style=hidden：不显示菜单，3 秒内按任意键才弹出。
# 隐藏时 gfxterm 只有纯黑底，所以用 background_image 铺这张图。
# 中文提示直接烘焙进 PNG —— GRUB 自己没中文字体，但 PNG 里没有字形限制。
idle = Image.open(os.path.join(BRAND, "wallpaper-hero.png")).convert("RGB").resize((1920, 1080), Image.LANCZOS)
idle = ImageEnhance.Brightness(idle).enhance(0.38)
idle = ImageEnhance.Color(idle).enhance(0.90)
idle = idle.convert("RGBA")

_idle_overlay = Image.new("RGBA", idle.size, (3, 8, 20, 0))
_id = ImageDraw.Draw(_idle_overlay)
# 底部渐暗，让提示文字压得住
for y in range(760, 1080):
    a = int(150 * ((y - 760) / 320.0) ** 1.6)
    _id.line([(0, y), (1920, y)], fill=(3, 8, 20, a))
idle = Image.alpha_composite(idle, _idle_overlay)

_idle_text = Image.new("RGBA", idle.size, (0, 0, 0, 0))
_td = ImageDraw.Draw(_idle_text)


def _cjk_font_index(path, want="Noto Sans CJK SC"):
    """在 ttc 里找简体中文那一面（同名字体在 ttc 里有 JP/KR/SC/TC/HK 多面）。"""
    for i in range(12):
        try:
            f = ImageFont.truetype(path, 40, index=i)
        except Exception:
            break
        if f.getname()[0] == want:
            return i
    return 0


_cjk_path = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
_zh = ImageFont.truetype(_cjk_path, 42, index=_cjk_font_index(_cjk_path))
_en = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 25)
for _text, _font, _y, _fill in [
    ("按任意键选择启动模式", _zh, 946, (206, 222, 255, 255)),
    ("Press any key for boot options", _en, 998, (126, 158, 212, 255)),
]:
    # 先画一层暗影再画正文，避免压在亮色壁纸上看不清
    _td.text((960 + 2, _y + 2), _text, font=_font, fill=(2, 6, 16, 190), anchor="mm")
    _td.text((960, _y), _text, font=_font, fill=_fill, anchor="mm")
idle = Image.alpha_composite(idle, _idle_text).convert("RGB")
idle.save(os.path.join(GRUB, "idle.png"))
print("grub idle done")
