#!/usr/bin/env python3
"""把 SoloLexis 的 iOS 界面截图加工成横版宣传图。

输出两个上架/宣传规格：
  - promo-5244x2950.png (16:9 主宣传图)
  - promo-3840x1646.png (21:9 超宽横幅)

视觉沿用品牌手册 v7：135° 品牌渐变底板 + 右下暖橙微光 + 三机错位排布。
"""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
SHOTS = ROOT / 'appstore' / 'ios'
OUT = ROOT / 'appstore' / 'promo'
ICON = ROOT / 'brand' / 'sololexis-logo.png'

HELV = '/System/Library/Fonts/HelveticaNeue.ttc'
AVENIR = '/System/Library/Fonts/Avenir Next.ttc'


def font(path, index, size):
    return ImageFont.truetype(path, size, index=index)


def gradient_bg(w, h):
    """135° 品牌渐变 + 右下角一抹极淡暖橙（#FFB27F 24%）。"""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    t = (xx / max(w - 1, 1) + yy / max(h - 1, 1)) / 2.0
    t = np.clip(t, 0, 1)[..., None]
    c0 = np.array([0x4A, 0x93, 0xFF], np.float32)
    c1 = np.array([0x14, 0x67, 0xFE], np.float32)
    c2 = np.array([0x0C, 0x50, 0xD6], np.float32)
    a = c0 * (1 - t) + c1 * t
    b = c1 * (1 - t) + c2 * t
    arr = a * (1 - t) + b * t
    # 右下暖橙柔光
    dx = (xx - w * 0.92) / (w * 0.55)
    dy = (yy - h * 0.95) / (h * 0.55)
    glow = np.exp(-(dx * dx + dy * dy) * 2.2) * 0.24
    warm = np.array([0xFF, 0xB2, 0x7F], np.float32)
    arr = arr * (1 - glow[..., None]) + warm * glow[..., None]
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), 'RGB')


def phone(shot, height, corner=52, border=10):
    """把竖版截图等比缩成带白边与圆角的手机卡片，返回 RGBA。"""
    src = Image.open(shot).convert('RGB')
    inner_w = round(height * src.width / src.height)
    inner = src.resize((inner_w, height), Image.Resampling.LANCZOS)
    w, h = inner_w + border * 2, height + border * 2
    card = Image.new('RGBA', (w, h), (255, 255, 255, 255))
    mask = Image.new('L', (inner_w, height), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, inner_w - 1, height - 1), radius=max(8, corner - border), fill=255)
    card.paste(inner, (border, border), mask)
    outer = Image.new('L', (w, h), 0)
    ImageDraw.Draw(outer).rounded_rectangle((0, 0, w - 1, h - 1), radius=corner, fill=255)
    card.putalpha(outer)
    return card


def paste_shadow(canvas, card, x, y, blur=46, dy=26, alpha=90):
    """柔和投影 + 卡片本体。"""
    pad = blur * 3
    sh = Image.new('RGBA', (card.width + pad * 2, card.height + pad * 2), (0, 0, 0, 0))
    smask = Image.new('L', sh.size, 0)
    smask.paste(card.getchannel('A'), (pad, pad))
    sh.putalpha(smask.point(lambda v: v * alpha // 255))
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    canvas.alpha_composite(sh, (x - pad, y - pad + dy))
    canvas.alpha_composite(card, (x, y))


def draw_copy(canvas, *, x, y_icon, icon_size, title_size, sub_size, tag_size,
              body_size, foot_size, gap, bullets, foot_y):
    d = ImageDraw.Draw(canvas)
    icon = Image.open(ICON).convert('RGBA').resize((icon_size, icon_size), Image.Resampling.LANCZOS)
    # 图标白底圆角外圈，让它在蓝色渐变上更干净
    canvas.alpha_composite(icon, (x, y_icon))

    f_title = font(AVENIR, 0, title_size)
    f_sub = font(AVENIR, 2, sub_size)
    f_tag = font(HELV, 0, tag_size)
    f_body = font(HELV, 0, body_size)
    f_foot = font(HELV, 0, foot_size)

    y = y_icon + icon_size + gap * 1.15
    d.text((x, y), 'SoloLexis', font=f_title, fill=(255, 255, 255, 255))
    y += title_size * 1.18
    d.text((x, y), 'Quiet Language Practice', font=f_sub, fill=(255, 255, 255, 235))
    y += sub_size * 1.45
    d.text((x, y), 'Practice quietly, say it steadily.', font=f_tag, fill=(210, 230, 255, 240))
    y += tag_size * 1.9

    for line in bullets:
        # 暖橙圆点（品牌第三色，作为唯一暖点）
        r = max(6, body_size * 0.13)
        d.ellipse((x, y + body_size * 0.42 - r, x + 2 * r, y + body_size * 0.42 + r),
                  fill=(0xF2, 0x8C, 0x5A, 255))
        d.text((x + 2 * r + body_size * 0.45, y), line, font=f_body, fill=(255, 255, 255, 230))
        y += body_size * 1.65

    d.text((x, foot_y), 'Local-first  ·  English · Japanese · German · Spanish',
           font=f_foot, fill=(210, 230, 255, 205))


def build_16_9():
    w, h = 5244, 2950
    canvas = gradient_bg(w, h).convert('RGBA')
    draw_copy(
        canvas, x=340, y_icon=390, icon_size=330, title_size=280, sub_size=122,
        tag_size=82, body_size=62, foot_size=52, gap=110,
        bullets=[
            "Write what you'd say — one sentence at a time",
            'Get a four-dimension score and one upgrade expression',
            'Rewrite, compare, then read it out loud',
        ],
        foot_y=2620,
    )
    shots = [SHOTS / '01-home.png', SHOTS / '02-practice-feedback.png', SHOTS / '03-writing.png']
    h_phone = 2020
    cards = [phone(p, h_phone, corner=64, border=12) for p in shots]
    cw = cards[0].width
    step = 865
    x0 = 2500
    positions = [(x0, 520), (x0 + step, 430), (x0 + step * 2, 520)]
    for card, (x, y) in zip(cards, positions):
        paste_shadow(canvas, card, x, y, blur=70, dy=40, alpha=95)
    canvas.convert('RGB').save(OUT / 'promo-5244x2950.png', optimize=True)


def build_21_9():
    w, h = 3840, 1646
    canvas = gradient_bg(w, h).convert('RGBA')
    draw_copy(
        canvas, x=220, y_icon=210, icon_size=175, title_size=168, sub_size=72,
        tag_size=48, body_size=38, foot_size=32, gap=68,
        bullets=[
            "Write what you'd say — one sentence at a time",
            'Four-dimension score + one upgrade expression',
        ],
        foot_y=1460,
    )
    shots = [SHOTS / '01-home.png', SHOTS / '02-practice-feedback.png', SHOTS / '03-writing.png']
    h_phone = 1280
    cards = [phone(p, h_phone, corner=44, border=8) for p in shots]
    step = cards[0].width + 85
    x0 = 1710
    positions = [(x0, 230), (x0 + step, 165), (x0 + step * 2, 230)]
    for card, (x, y) in zip(cards, positions):
        paste_shadow(canvas, card, x, y, blur=46, dy=24, alpha=90)
    canvas.convert('RGB').save(OUT / 'promo-3840x1646.png', optimize=True)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    build_16_9()
    build_21_9()
    for p in sorted(OUT.glob('*.png')):
        print(p.relative_to(ROOT), Image.open(p).size)


if __name__ == '__main__':
    main()
