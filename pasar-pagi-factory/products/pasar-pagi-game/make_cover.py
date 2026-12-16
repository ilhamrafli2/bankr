#!/usr/bin/env python3
"""Procedural cover art for Morning Market Rush (PIL only, no external assets)."""
from PIL import Image, ImageDraw, ImageFont
import os

HERE = os.path.dirname(os.path.abspath(__file__))
BOLD = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"
REG = "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"
EMOJI = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"

def font(path, size):
    return ImageFont.truetype(path, size)

def emoji_img(char, size):
    """Render a color emoji via Noto Color Emoji (fixed 109px strike), scaled."""
    try:
        f = ImageFont.truetype(EMOJI, 109)
        img = Image.new("RGBA", (140, 140), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        d.text((8, 8), char, font=f, embedded_color=True)
        bbox = img.getbbox()
        if bbox:
            img = img.crop(bbox)
        return img.resize((size, size), Image.LANCZOS)
    except Exception:
        return None

def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))

def make(W, H, out, compact=False):
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img, "RGBA")
    # sky gradient
    top, mid, bot = (255, 227, 163), (247, 165, 107), (138, 75, 42)
    for y in range(H):
        t = y / H
        c = lerp(top, mid, t * 1.6) if t < 0.62 else lerp(mid, bot, (t - 0.62) / 0.38)
        d.line([(0, y), (W, y)], fill=c)
    s = W / 1260.0
    # sun + glow
    sx, sy, sr = int(W * 0.87), int(H * 0.20), int(62 * s) + 18
    for r, a in [(sr * 2, 40), (int(sr * 1.5), 70)]:
        d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(247, 201, 72, a))
    d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(247, 201, 72))
    d.ellipse([sx - sr, sy - sr, sx + int(sr * .4), sy + int(sr * .4)], fill=(255, 243, 176))
    # clouds
    for cx, cy, cs in [(0.12, 0.14, 1.0), (0.42, 0.09, 0.7), (0.68, 0.16, 0.55)]:
        x, y, r = int(W * cx), int(H * cy), int(34 * s * cs) + 12
        for dx, dy, rr in [(-r, 6, int(r * .75)), (0, -int(r * .45), r), (r, 6, int(r * .8))]:
            d.ellipse([x + dx - rr, y + dy - rr, x + dx + rr, y + dy + rr], fill=(255, 255, 255, 235))
        d.rounded_rectangle([x - int(r * 1.8), y, x + int(r * 1.8), y + int(r * .8)], radius=int(r * .4), fill=(255, 255, 255, 235))
    # hills
    d.ellipse([-int(W*.25), int(H*.72), int(W*.45), int(H*1.25)], fill=(90, 166, 90))
    d.ellipse([int(W*.5), int(H*.76), int(W*1.25), int(H*1.3)], fill=(58, 138, 76))
    # stall: posts + counter
    counter_y = int(H * (0.80 if not compact else 0.82))
    post_x = [int(W * .07), int(W * .93)]
    for x in post_x:
        d.rectangle([x - int(9*s)-3, int(H*.30), x + int(9*s)+3, counter_y + int(30*s)], fill=(110, 60, 30))
    # awning (striped, scalloped)
    aw_y0, aw_y1 = int(H * .322), int(H * .45)
    stripe = max(28, int(64 * s))
    x = int(W * .045)
    i = 0
    while x < int(W * .955):
        col = (214, 69, 65) if i % 2 == 0 else (255, 247, 230)
        d.rectangle([x, aw_y0, min(x + stripe, int(W*.955)), aw_y1], fill=col)
        # scallop
        cx = x + stripe // 2
        d.ellipse([cx - stripe//2, aw_y1 - stripe//3, cx + stripe//2, aw_y1 + stripe//3], fill=col)
        x += stripe; i += 1
    d.rectangle([int(W*.045), aw_y0, int(W*.955), aw_y0 + max(5, int(9*s))], fill=(138, 75, 42))
    # counter
    d.rounded_rectangle([int(W*.06), counter_y, int(W*.94), int(H*.965)], radius=int(16*s)+6, fill=(168, 101, 50), outline=(110, 60, 30), width=max(3, int(6*s)))
    for k in range(1, 4):
        yy = counter_y + int((H*.965 - counter_y) * k / 4)
        d.line([(int(W*.07), yy), (int(W*.93), yy)], fill=(138, 75, 42), width=max(2, int(3*s)))
    # crates of items on counter
    items = ["🌶️", "🍅", "🍌", "🥚", "🐟", "🍞", "☕", "🍉"]
    n = len(items)
    crate_w = int(W * .105); gap = int(W * .008)
    total = n * crate_w + (n - 1) * gap
    x0 = (W - total) // 2
    crate_h = int(H * .115)
    for idx, em in enumerate(items):
        cx0 = x0 + idx * (crate_w + gap)
        cy1 = counter_y + int(6*s)
        cy0 = cy1 - crate_h
        d.rounded_rectangle([cx0, cy0, cx0 + crate_w, cy1], radius=8, fill=(255, 238, 203), outline=(138, 75, 42), width=max(2, int(4*s)))
        e = emoji_img(em, int(crate_w * .78))
        if e:
            img.paste(e, (cx0 + (crate_w - e.width)//2, cy0 - int(crate_h*.28)), e)
    # title
    title_size = int(W * (0.088 if not compact else 0.105))
    f_title = font(BOLD, title_size)
    f_sub = font(BOLD, int(title_size * .46))
    f_tag = font(REG, max(17, int(W * .021)))
    ty = int(H * .045)
    d.text((W//2 + 4, ty + 4), "MORNING MARKET", font=f_title, fill=(138, 75, 42), anchor="ma", stroke_width=2, stroke_fill=(138,75,42))
    d.text((W//2, ty), "MORNING MARKET", font=f_title, fill=(59, 35, 20), anchor="ma", stroke_width=2, stroke_fill=(255, 247, 230))
    d.text((W//2, ty + title_size + int(6*s)), "— MARKET RUSH —", font=f_sub, fill=(214, 69, 65), anchor="ma", stroke_width=2, stroke_fill=(255, 247, 230))
    # tagline pill
    tag = "Serve the morning crowd. Fill the basket. Beat the clock!"
    tw = d.textlength(tag, font=f_tag)
    py = int(H * (0.545 if not compact else 0.52))
    pad = int(18*s) + 8
    d.rounded_rectangle([W//2 - tw//2 - pad, py, W//2 + tw//2 + pad, py + int(f_tag.size*1.9)], radius=int(f_tag.size*0.95), fill=(255, 247, 230, 238), outline=(138,75,42), width=max(2,int(3*s)))
    d.text((W//2, py + int(f_tag.size*.42)), tag, font=f_tag, fill=(59,35,20), anchor="ma")
    # coins
    for cx, cy, r in [(0.10, 0.60, 26), (0.90, 0.60, 26), (0.155, 0.665, 18), (0.845, 0.665, 18)]:
        x, y, rr = int(W*cx), int(H*cy), int(r*s)+8
        d.ellipse([x-rr, y-rr, x+rr, y+rr], fill=(247,201,72), outline=(185,125,10), width=max(2,int(4*s)))
        d.text((x, y), "¢", font=font(BOLD, int(rr*1.15)), fill=(185,125,10), anchor="mm")
    img.save(out, "PNG")
    print(out, img.size, os.path.getsize(out))

if __name__ == "__main__":
    make(1260, 630, os.path.join(HERE, "cover.png"))
    make(630, 500, os.path.join(HERE, "thumbnail.png"), compact=True)
