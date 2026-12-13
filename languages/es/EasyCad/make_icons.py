"""Gera os ícones do EasyCad.

Uso (na pasta EasyCad):
    python make_icons.py                 # logo provisória
    python make_icons.py caminho/logo.png  # usa a logo da equipe
"""
import math
import os
import sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
SIZES = {"16x16.png": 16, "16x16@2x.png": 32, "32x32.png": 32, "32x32@2x.png": 64, "64x64.png": 64}


def save_set(img, folder):
    os.makedirs(folder, exist_ok=True)
    for name, px in SIZES.items():
        img.resize((px, px), Image.LANCZOS).save(os.path.join(folder, name))


def square_logo(path):
    """Centraliza a logo em um quadrado transparente de 512 px, sem distorcer."""
    im = Image.open(path).convert("RGBA")
    bbox = im.getbbox()
    if bbox:
        im = im.crop(bbox)
    side = 512
    margin = 24
    scale = min((side - 2 * margin) / im.width, (side - 2 * margin) / im.height)
    im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.LANCZOS)
    canvas = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    canvas.paste(im, ((side - im.width) // 2, (side - im.height) // 2), im)
    return canvas


def placeholder_logo():
    s = 512
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pts = [(s / 2 + 230 * math.cos(math.radians(60 * i + 30)), s / 2 + 230 * math.sin(math.radians(60 * i + 30))) for i in range(6)]
    d.polygon(pts, fill=(22, 32, 58, 255))
    d.line(pts + [pts[0]], fill=(255, 140, 0, 255), width=22, joint="curve")
    try:
        font = ImageFont.truetype("DejaVuSans-Bold.ttf", 210)
    except OSError:
        font = ImageFont.load_default()
    d.text((s / 2, s / 2), "RT", fill=(255, 255, 255, 255), font=font, anchor="mm")
    return im


def gear(size, color, teeth=10, cx=0.5, cy=0.5, r=0.38):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = (size * cx, size * cy)
    ro, ri = size * r, size * r * 0.78
    pts = []
    for i in range(teeth):
        a = 2 * math.pi * i / teeth
        step = 2 * math.pi / teeth
        for off, rad in ((-0.30, ri), (-0.18, ro), (0.18, ro), (0.30, ri)):
            ang = a + off * step * 1.6
            pts.append((c[0] + rad * math.cos(ang), c[1] + rad * math.sin(ang)))
    d.polygon(pts, fill=color)
    hole = size * r * 0.28
    d.ellipse((c[0] - hole, c[1] - hole, c[0] + hole, c[1] + hole), fill=(0, 0, 0, 0))
    return im


def spur_icon():
    big = 512
    return gear(big, (66, 133, 200, 255), teeth=12, r=0.42)


def bevel_icon():
    big = 512
    base = Image.new("RGBA", (big, big), (0, 0, 0, 0))
    a = gear(big, (240, 130, 40, 255), teeth=10, cx=0.40, cy=0.60, r=0.30)
    b = gear(big, (66, 133, 200, 255), teeth=8, cx=0.66, cy=0.34, r=0.24)
    base.alpha_composite(a)
    base.alpha_composite(b)
    return base


def main():
    logo = square_logo(sys.argv[1]) if len(sys.argv) > 1 else placeholder_logo()
    save_set(logo, os.path.join(HERE, "resources"))
    logo.save(os.path.join(HERE, "resources", "logo-original.png"))
    save_set(spur_icon(), os.path.join(HERE, "tools", "spur", "resources"))
    save_set(bevel_icon(), os.path.join(HERE, "tools", "bevel", "resources"))
    print("Iconos generados.")


if __name__ == "__main__":
    main()
