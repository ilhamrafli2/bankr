"""Compose labeled contact sheet from preview/thumbs/*.png (PIL)."""
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
THUMBS = os.path.join(ROOT, "preview", "thumbs")
OUT = os.path.join(ROOT, "preview", "contact_sheet_all_props.png")

names = sorted(f[:-4] for f in os.listdir(THUMBS) if f.endswith(".png"))
COLS = 6
CELL_W, CELL_H, LABEL_H = 360, 340, 34
rows = (len(names) + COLS - 1) // COLS
sheet = Image.new("RGB", (COLS * CELL_W, rows * (CELL_H + LABEL_H) + 90),
                  (247, 227, 188))
draw = ImageDraw.Draw(sheet)

def font(size):
    for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

title = f"Morning Market — Cozy Southeast Asian Street Market Pack · {len(names)} props"
draw.text((24, 26), title, fill=(90, 55, 25), font=font(30))
label_font = font(19)
for i, name in enumerate(names):
    cx = (i % COLS) * CELL_W
    cy = 90 + (i // COLS) * (CELL_H + LABEL_H)
    draw.rounded_rectangle([cx + 8, cy + 8, cx + CELL_W - 8, cy + CELL_H - 4],
                           radius=16, fill=(252, 244, 224))
    img = Image.open(os.path.join(THUMBS, name + ".png")).convert("RGBA")
    img.thumbnail((CELL_W - 36, CELL_H - 36))
    sheet.paste(img, (cx + (CELL_W - img.width) // 2,
                      cy + (CELL_H - img.height) // 2), img)
    label = name.replace("_", " ")
    tw = draw.textlength(label, font=label_font)
    draw.text((cx + (CELL_W - tw) / 2, cy + CELL_H + 4), label,
              fill=(90, 55, 25), font=label_font)
sheet.save(OUT)
print(f"contact sheet: {OUT} {sheet.size} props={len(names)}")
