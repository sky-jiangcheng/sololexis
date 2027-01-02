#!/usr/bin/env python3
"""生成 App Store Connect「搜索结果」素材（Search Results）。

输出三个尺寸，共用同一套放大字号的版式，保证缩略图里也能一眼认出：
  - search-5244x2950.png (16:9)
  - search-3840x2560.png (3:2)
  - search-1920x1280.png (3:2)

设计：品牌 v7 渐变底 + 左上大号 SoloLexis 字标与副标题 + 一句价值主张
      + 右侧一台 13" iPad 界面卡（圆角白边 + 柔和投影）。
"""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'appstore' / 'search-results'
SHOT = ROOT / 'appstore' / 'ipad' / '01-home.png'
ICON = ROOT / 'brand' / 'sololexis-logo.png'

HELV = '/System/Library/Fonts/HelveticaNeue.ttc'
AVENIR = '/System/Library/Fonts/Avenir Next.ttc'
SIZES = [(5244, 2950), (3840, 2560), (1920, 1280)]


def font(path, index, size):
    return ImageFont.truetype(path, max(1, round(size)), index=index)


def gradient_bg(w, h):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    t = np.clip((xx / max(w - 1, 1) + yy / max(h - 1, 1)) / 2.0, 0, 1)[..., None]
    c0 = np.array([0x4A, 0x93, 0xFF], np.float32)
    c1 = np.array([0x14, 0x67, 0xFE], np.float32)
    c2 = np.array([0x0C, 0x50, 0xD6], np.float32)
    col = np.where(t < 0.5, c0 * (1 - 2 * t) + c1 * (2 * t), c1 * (2 - 2 * t) + c2 * (2 * t - 1))
    # 右下暖橙微光（品牌 ≤10% 的 Grow 色）
    d = np.sqrt(((xx - w * 0.96) / (w * 0.55)) ** 2 + ((yy - h * 0.98) / (h * 0.55)) ** 2)
    glow = np.clip(1 - d, 0, 1)[..., None] ** 2 * 0.24
    col = col * (1 - glow) + np.array([0xF2, 0x8C, 0x5A], np.float32) * glow
    return Image.fromarray(np.clip(col, 0, 255).astype(np.uint8), 'RGB').convert('RGBA')


def fit_exact(src_path, w, h):
    im = Image.open(src_path).convert('RGB')
    target = w / h
    sw, sh = im.size
    if sw / sh > target:
        nw = round(sh * target)
        left = (sw - nw) // 2
        im = im.crop((left, 0, left + nw, sh))
    else:
        nh = round(sw / target)
        top = (sh - nh) // 2
        im = im.crop((0, top, sw, top + nh))
    return im.resize((w, h), Image.Resampling.LANCZOS)


def paste_shadow(canvas, card, x, y, blur, dy, alpha):
    pad = blur * 3
    sh = Image.new('RGBA', (card.width + pad * 2, card.height + pad * 2), (0, 0, 0, 0))
    mask = Image.new('L', sh.size, 0)
    mask.paste(card.getchannel('A'), (pad, pad))
    sh.putalpha(mask.point(lambda v: v * alpha // 255))
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    canvas.alpha_composite(sh, (x - pad, y - pad + dy))
    canvas.alpha_composite(card, (x, y))


def render(w, h):
    s = w / 3840.0  # 以 3840 宽为基准等比缩放全部元素
    canvas = gradient_bg(w, h)
    d = ImageDraw.Draw(canvas)

    x = round(w * 0.065)
    icon = round(190 * s)
    y = round(h * 0.5 - (icon + 100 * s + 155 * s + 165 * s + 95 * s + 60 * s) / 2)
    canvas.alpha_composite(Image.open(ICON).convert('RGBA').resize((icon, icon), Image.Resampling.LANCZOS), (x, y))

    y += round(icon + 48 * s)
    d.text((x, y), 'SoloLexis', font=font(AVENIR, 0, 190 * s), fill=(255, 255, 255, 255))
    y += round(220 * s)
    d.text((x, y), 'Quiet Language Practice', font=font(AVENIR, 2, 74 * s), fill=(232, 242, 255, 245))
    y += round(150 * s)
    d.text((x, y), 'Write first, say it steadily.', font=font(HELV, 1, 58 * s), fill=(255, 255, 255, 235))
    y += round(110 * s)
    d.text((x, y), 'Four-dimension rubric  ·  One natural upgrade', font=font(HELV, 0, 40 * s), fill=(214, 232, 255, 215))
    d.text((x, y + round(64 * s)), 'Local-first  ·  EN / JA / DE / ES', font=font(HELV, 0, 36 * s), fill=(205, 226, 255, 195))

    # 右侧 iPad 卡：4:3，占画布约 44% 宽
    cw = round(w * 0.44)
    ch = round(cw * 3 / 4)
    border = max(4, round(10 * s))
    corner = max(8, round(32 * s))
    inner = fit_exact(SHOT, cw, ch).convert('RGBA')
    imask = Image.new('L', (cw, ch), 0)
    ImageDraw.Draw(imask).rounded_rectangle((0, 0, cw - 1, ch - 1), radius=corner, fill=255)
    inner.putalpha(imask)
    card = Image.new('RGBA', (cw + border * 2, ch + border * 2), (255, 255, 255, 255))
    omask = Image.new('L', card.size, 0)
    ImageDraw.Draw(omask).rounded_rectangle((0, 0, card.width - 1, card.height - 1), radius=corner + border, fill=255)
    card.putalpha(omask)
    card.alpha_composite(inner, (border, border))
    paste_shadow(canvas, card, round(w * 0.525), (h - card.height) // 2,
                 blur=round(52 * s), dy=round(28 * s), alpha=95)

    out = OUT / f'search-{w}x{h}.png'
    canvas.convert('RGB').save(out, optimize=True)
    print(out.relative_to(ROOT), Image.open(out).size)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for w, h in SIZES:
        render(w, h)


if __name__ == '__main__':
    main()
