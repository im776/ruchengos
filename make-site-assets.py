#!/usr/bin/env python3
"""生成官网（docs/）用的网页版图片：从 artifacts/ 的 PNG 转成 JPEG，体积小一半。

用法: python3 make-site-assets.py
产物: docs/img/*.jpg（hero 背景 + 截图）、docs/img/icon-*.png（favicon / 头像）
"""
import os
from PIL import Image

BASE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.join(BASE, "artifacts")
OUT = os.path.join(BASE, "docs", "img")
os.makedirs(OUT, exist_ok=True)


def jpg(src, dst, width=None, q=82):
    im = Image.open(os.path.join(ART, src)).convert("RGB")
    if width and im.width > width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    im.save(os.path.join(OUT, dst), "JPEG", quality=q, optimize=True, progressive=True)
    print("%-28s %s  %4.0f KB" % (dst, im.size, os.path.getsize(os.path.join(OUT, dst)) / 1024))


def png(src, dst, size):
    im = Image.open(os.path.join(ART, src)).convert("RGBA")
    im = im.resize((size, size), Image.LANCZOS)
    im.save(os.path.join(OUT, dst), "PNG", optimize=True)
    print("%-28s %s  %4.0f KB" % (dst, im.size, os.path.getsize(os.path.join(OUT, dst)) / 1024))


# hero 背景（4K 壁纸压到 1920）
jpg("rucheng-wallpaper-3840x2160.png", "hero.jpg", width=1920, q=80)

# 实机截图（原图 1280x800，直接转 JPEG q82）
SHOTS = {
    "screenshot-1-desktop.png": "desktop.jpg",
    # 如承 Web UI 那张用 Edge 的截图（screenshot-9-edge.png）——
    # screenshot-2-rucheng-chat.png 是 12/23 用 Falkon 拍的，和现在的 Edge 默认浏览器对不上
    "screenshot-9-edge.png": "chat.jpg",
    "screenshot-9-assistant.png": "assistant.jpg",
    "screenshot-3-login.png": "login.jpg",
    "screenshot-8-window-buttons.png": "buttons.jpg",
    "screenshot-5-grub.png": "grub.jpg",
    "screenshot-6-plymouth.png": "plymouth.jpg",
    "screenshot-7-ksplash.png": "ksplash.jpg",
    "screenshot-4-persistence.png": "persistence.jpg",
}
for src, dst in SHOTS.items():
    jpg(src, dst, q=82)

# 图标（favicon / 页头 / apple-touch）
png("rucheng-icon-512.png", "icon-512.png", 512)
png("rucheng-icon-512.png", "icon-128.png", 128)
png("rucheng-icon-512.png", "favicon.png", 64)
png("rucheng-icon-512.png", "apple-touch-icon.png", 180)

total = sum(os.path.getsize(os.path.join(OUT, f)) for f in os.listdir(OUT))
print("总计 %.1f MB → %s" % (total / 1048576, OUT))
