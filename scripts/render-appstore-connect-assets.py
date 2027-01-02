#!/usr/bin/env python3
"""生成 App Store Connect 所需的 6 个尺寸的 App 预览与 App 截屏。

App Preview:
  - preview-1920x886.png   横版预览封面
  - preview-886x1920.png   竖版预览封面
App Screenshots (每尺寸 4 张，覆盖 首页 / 对话反馈 / 写作 / 设置):
  - 2556 x 1179 (横)  ·  1179 x 2556 (竖)
  - 2622 x 1206 (横)  ·  1206 x 2622 (竖)

设计分工：
  - App 截屏：竖版为纯 App 界面（无额外装饰）；横版为品牌渐变底 + 三机错位并排，
    不叠加宣传文案，保持 Apple 对截屏展示真实 UI 的要求。
  - App 预览：品牌渐变底 + 四步练习闭环说明 + 界面，作为预览封面。
"""
from pathlib import Path
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
SHOTS = ROOT / 'appstore' / 'ios'
OUT = ROOT / 'appstore' / 'connect'

sys.path.insert(0, str(Path(__file__).resolve().parent))
try:
    from render_appstore_promo import gradient_bg, phone, paste_shadow, ICON, HELV, AVENIR, font
except ModuleNotFoundError:
    # 受管 Python 对工作区同目录 import 有限制时，内联同款工具函数
    from PIL import ImageFilter
    from PIL import Image as _Image

    ICON = ROOT / 'brand' / 'sololexis-logo.png'
    HELV = '/System/Library/Fonts/HelveticaNeue.ttc'
    AVENIR = '/System/Library/Fonts/Avenir Next.ttc'

    def font(path, index, size):
        return ImageFont.truetype(path, size, index=index)

    def gradient_bg(w, h):
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        t = (xx / max(w - 1, 1) + yy / max(h - 1, 1)) / 2.0
        t = np.clip(t, 0, 1)[..., None]
        c0 = np.array([0x4A, 0x93, 0xFF], np.float32)
        c1 = np.array([0x14, 0x67, 0xFE], np.float32)
        c2 = np.array([0x0C, 0x50, 0xD6], np.float32)
        a = c0 * (1 - t) + c1 * t
        b = c1 * (1 - t) + c2 * t
        arr = a * (1 - t) + b * t
        dx = (xx - w * 0.92) / (w * 0.55)
        dy = (yy - h * 0.95) / (h * 0.55)
        glow = np.exp(-(dx * dx + dy * dy) * 2.2) * 0.24
        warm = np.array([0xFF, 0xB2, 0x7F], np.float32)
        arr = arr * (1 - glow[..., None]) + warm * glow[..., None]
        return _Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), 'RGB')

    def phone(shot, height, corner=52, border=10):
        src = _Image.open(shot).convert('RGB')
        inner_w = round(height * src.width / src.height)
        inner = src.resize((inner_w, height), _Image.Resampling.LANCZOS)
        w, h = inner_w + border * 2, height + border * 2
        card = _Image.new('RGBA', (w, h), (255, 255, 255, 255))
        mask = _Image.new('L', (inner_w, height), 0)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, inner_w - 1, height - 1), radius=max(8, corner - border), fill=255)
        card.paste(inner, (border, border), mask)
        outer = _Image.new('L', (w, h), 0)
        ImageDraw.Draw(outer).rounded_rectangle((0, 0, w - 1, h - 1), radius=corner, fill=255)
        card.putalpha(outer)
        return card

    def paste_shadow(canvas, card, x, y, blur=46, dy=26, alpha=90):
        pad = blur * 3
        sh = _Image.new('RGBA', (card.width + pad * 2, card.height + pad * 2), (0, 0, 0, 0))
        smask = _Image.new('L', sh.size, 0)
        smask.paste(card.getchannel('A'), (pad, pad))
        sh.putalpha(smask.point(lambda v: v * alpha // 255))
        sh = sh.filter(ImageFilter.GaussianBlur(blur))
        canvas.alpha_composite(sh, (x - pad, y - pad + dy))
        canvas.alpha_composite(card, (x, y))

SHOT_FILES = [
    '01-home.png',
    '02-practice-feedback.png',
    '03-writing.png',
    '04-settings.png',
]

PREVIEW_STEPS = [
    'Pick a micro-scene',
    "Type what you'd say",
    'Get a 4-dimension score + one upgrade',
    'Rewrite, compare, read it out loud',
]


def fit_exact(src_path, w, h):
    """居中裁剪到目标宽高比后等比缩放，零变形。"""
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


def make_vertical_screenshots(w, h):
    d = OUT / f'screenshots-{w}x{h}'
    d.mkdir(parents=True, exist_ok=True)
    for name in SHOT_FILES:
        fit_exact(SHOTS / name, w, h).save(d / name, optimize=True)


def make_horizontal_screenshots(w, h):
    """横版截屏：品牌渐变底 + 三机错位（中间为主角），不叠宣传文字。"""
    d = OUT / f'screenshots-{w}x{h}'
    d.mkdir(parents=True, exist_ok=True)
    orders = [
        [SHOT_FILES[0], SHOT_FILES[1], SHOT_FILES[2]],
        [SHOT_FILES[1], SHOT_FILES[0], SHOT_FILES[3]],
        [SHOT_FILES[2], SHOT_FILES[1], SHOT_FILES[3]],
        [SHOT_FILES[3], SHOT_FILES[0], SHOT_FILES[2]],
    ]
    scale = h / 1179.0
    h_phone = round(990 * scale)
    corner = round(34 * scale)
    border = max(5, round(6 * scale))
    blur = round(36 * scale)
    dy = round(20 * scale)
    alpha = 90
    for idx, trio in enumerate(orders, 1):
        canvas = gradient_bg(w, h).convert('RGBA')
        cards = [phone(SHOTS / n, h_phone, corner=corner, border=border) for n in trio]
        cw = cards[0].width
        gap = round(58 * scale)
        total = cw * 3 + gap * 2
        x0 = (w - total) // 2
        lift = round(46 * scale)
        positions = [(x0, (h - h_phone - border * 2) // 2 + lift),
                     (x0 + cw + gap, (h - h_phone - border * 2) // 2 - lift // 2),
                     (x0 + (cw + gap) * 2, (h - h_phone - border * 2) // 2 + lift)]
        for card, (x, y) in zip(cards, positions):
            paste_shadow(canvas, card, x, y, blur=blur, dy=dy, alpha=alpha)
        canvas.convert('RGB').save(d / SHOT_FILES[idx - 1], optimize=True)


def draw_preview_copy(canvas, *, x, y_icon, icon_size, title, sub, step, foot, gap):
    d = ImageDraw.Draw(canvas)
    icon = Image.open(ICON).convert('RGBA').resize((icon_size, icon_size), Image.Resampling.LANCZOS)
    canvas.alpha_composite(icon, (x, y_icon))
    y = y_icon + icon_size + gap * 0.7
    d.text((x, y), 'SoloLexis', font=font(AVENIR, 0, title), fill=(255, 255, 255, 255))
    y += title * 1.2
    d.text((x, y), 'Quiet Language Practice', font=font(AVENIR, 2, sub), fill=(255, 255, 255, 235))
    y += sub * 1.9
    for i, line in enumerate(PREVIEW_STEPS, 1):
        r = step * 0.42
        d.ellipse((x, y + step * 0.18 - r, x + 2 * r, y + step * 0.18 + r),
                  fill=(0xF2, 0x8C, 0x5A, 255))
        num = font(HELV, 1, round(step * 0.62))
        bb = d.textbbox((0, 0), str(i), font=num)
        d.text((x + r - (bb[2] - bb[0]) / 2, y + step * 0.18 - (bb[3] - bb[1]) / 2 - bb[1]),
               str(i), font=num, fill=(255, 255, 255, 255))
        d.text((x + 2 * r + step * 0.45, y), line, font=font(HELV, 0, step), fill=(255, 255, 255, 235))
        y += step * 1.65
    d.text((x, foot[0]), foot[1], font=font(HELV, 0, foot[2]), fill=(210, 230, 255, 205))


def make_preview_landscape(w=1920, h=886):
    canvas = gradient_bg(w, h).convert('RGBA')
    draw_preview_copy(
        canvas, x=110, y_icon=90, icon_size=115, title=112, sub=48, step=29,
        foot=(795, 'Local-first  ·  English · Japanese · German · Spanish', 24), gap=28,
    )
    h_phone = 760
    cards = [phone(SHOTS / '01-home.png', h_phone, corner=40, border=7),
             phone(SHOTS / '02-practice-feedback.png', h_phone, corner=40, border=7)]
    step = cards[0].width + 48
    x0 = 1030
    paste_shadow(canvas, cards[0], x0, 95, blur=38, dy=22, alpha=95)
    paste_shadow(canvas, cards[1], x0 + step, 55, blur=38, dy=22, alpha=95)
    canvas.convert('RGB').save(OUT / f'preview-{w}x{h}.png', optimize=True)


def make_preview_portrait(w=886, h=1920):
    canvas = gradient_bg(w, h).convert('RGBA')
    draw_preview_copy(
        canvas, x=90, y_icon=100, icon_size=120, title=112, sub=48, step=30,
        foot=(1765, 'Local-first  ·  EN / JA / DE / ES', 25), gap=30,
    )
    h_phone = 780
    cards = [phone(SHOTS / '01-home.png', h_phone, corner=40, border=7),
             phone(SHOTS / '02-practice-feedback.png', h_phone, corner=40, border=7)]
    cw = cards[0].width
    x0 = (w - (cw * 2 + 36)) // 2
    paste_shadow(canvas, cards[0], x0, 1010, blur=38, dy=22, alpha=95)
    paste_shadow(canvas, cards[1], x0 + cw + 36, 950, blur=38, dy=22, alpha=95)
    canvas.convert('RGB').save(OUT / f'preview-{w}x{h}.png', optimize=True)


IPAD_SHOTS = ROOT / 'appstore' / 'ipad'
IPAD_SHOTS_P = IPAD_SHOTS / 'portrait'


def ipad_card(src_path, w, corner=26, border=8):
    """4:3 平板卡片：圆角白边 + 界面，供预览封面使用。"""
    h = round(w * 3 / 4)
    inner = fit_exact(src_path, w, h).convert('RGBA')
    mask = Image.new('L', (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, w - 1, h - 1), radius=corner, fill=255)
    outer = Image.new('RGBA', (w + border * 2, h + border * 2), (255, 255, 255, 255))
    omask = Image.new('L', outer.size, 0)
    ImageDraw.Draw(omask).rounded_rectangle((0, 0, outer.width - 1, outer.height - 1),
                                            radius=corner + border, fill=255)
    outer.putalpha(omask)
    outer.alpha_composite(inner, (border, border))
    # 用界面自己的圆角裁掉内层直角
    inner.putalpha(mask)
    outer = Image.new('RGBA', (w + border * 2, h + border * 2), (255, 255, 255, 255))
    outer.putalpha(omask)
    outer.alpha_composite(inner, (border, border))
    return outer


def make_ipad_assets():
    """13 英寸 iPad 截屏与预览（App Store Connect 要求的 6 个尺寸）。"""
    OUT.mkdir(parents=True, exist_ok=True)
    # App 截屏：纯 iPad 界面（横用横屏源、竖用竖屏源），零装饰、零变形
    for w, h, src_dir in [
        (2732, 2048, IPAD_SHOTS), (2752, 2064, IPAD_SHOTS),
        (2048, 2732, IPAD_SHOTS_P), (2064, 2752, IPAD_SHOTS_P),
    ]:
        d = OUT / f'screenshots-{w}x{h}'
        d.mkdir(parents=True, exist_ok=True)
        for name in SHOT_FILES:
            fit_exact(src_dir / name, w, h).save(d / name, optimize=True)

    # 预览横版 1600×1200：左文案 + 右 iPad 大卡
    canvas = gradient_bg(1600, 1200).convert('RGBA')
    draw_preview_copy(
        canvas, x=80, y_icon=76, icon_size=96, title=86, sub=38, step=24,
        foot=(1090, 'Local-first  ·  English · Japanese · German · Spanish', 21), gap=24,
    )
    card = ipad_card(IPAD_SHOTS / '01-home.png', 840, corner=26, border=8)
    paste_shadow(canvas, card, 700, 300, blur=42, dy=24, alpha=95)
    canvas.convert('RGB').save(OUT / 'preview-1600x1200.png', optimize=True)

    # 预览竖版 1200×1600：上文案 + 下 iPad 大卡
    canvas = gradient_bg(1200, 1600).convert('RGBA')
    draw_preview_copy(
        canvas, x=90, y_icon=70, icon_size=92, title=84, sub=36, step=23,
        foot=(1515, 'Local-first  ·  EN / JA / DE / ES', 21), gap=22,
    )
    card = ipad_card(IPAD_SHOTS / '02-practice-feedback.png', 980, corner=30, border=9)
    paste_shadow(canvas, card, (1200 - card.width) // 2, 700, blur=42, dy=24, alpha=95)
    canvas.convert('RGB').save(OUT / 'preview-1200x1600.png', optimize=True)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    if '--ipad' in sys.argv:
        make_ipad_assets()
    else:
        make_preview_landscape()
        make_preview_portrait()
        for w, h in [(2556, 1179), (1179, 2556), (2622, 1206), (1206, 2622)]:
            if w > h:
                make_horizontal_screenshots(w, h)
            else:
                make_vertical_screenshots(w, h)
    for p in sorted(OUT.rglob('*.png')):
        if '--ipad' in sys.argv and not (p.name.startswith('preview-1600x1200') or p.name.startswith('preview-1200x1600') or any(s in str(p) for s in ['2732x2048', '2048x2732', '2752x2064', '2064x2752'])):
            continue
        print(p.relative_to(ROOT), Image.open(p).size)


if __name__ == '__main__':
    main()
