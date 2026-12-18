#!/usr/bin/env python3
"""Math Notes macOS app icon generator: dark-theme formula and parabola.

Draws a macOS rounded-square icon (824x824 body inside a 1024x1024 canvas,
corner radius 185) with a soft drop shadow and subtle light rim.
Background matches the app's dark theme (--background #151618), with "y = x^2"
in SF Mono (#deded9) at the top left and a muted cyan parabola above a faint
x-axis. At 16, 32, and 64 px only the parabola is drawn so small sizes stay sharp.

Usage: python3 generate_icon.py [--preview preview.png]
Writes AppIcon.iconset, AppIcon.icns, and AppIcon-1024.png next to this script.
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
FONT = Path("/System/Library/Fonts/SFNSMono.ttf")
SIZES = [(16, 1), (16, 2), (32, 1), (32, 2), (128, 1), (128, 2), (256, 1), (256, 2), (512, 1), (512, 2)]
BG_TOP = (31, 32, 36)          # slightly lighter than dark page background at top
BG_BOTTOM = (21, 22, 24)       # #151618 — dark theme page background
TEXT = (222, 222, 217)         # #deded9 — dark theme foreground text
CURVE = (98, 184, 212)         # muted cyan matching the page accent
AXIS = (222, 222, 217, 60)

# Layout in 824x824 body coordinates.
BIG = {"axis_y": 676, "axis_x": (70, 754), "axis_w": 5, "vertex": (412, 676), "arm_x": 252, "arm_top": 300,
       "stroke": 30, "glow": 18}
SMALL = {"axis_y": 640, "axis_x": (90, 734), "axis_w": 16, "vertex": (412, 640), "arm_x": 270, "arm_top": 170,
         "stroke": 66, "glow": 0}
FORMULA = "y = x"
FORMULA_AT = (74, 66)
FORMULA_SIZE = 116


def rounded_mask(size: int, body: int, radius: float, ss: int = 4) -> Image.Image:
    """Supersampled rounded-square alpha mask centered on a size x size canvas."""
    big = Image.new("L", (size * ss, size * ss), 0)
    off = (size - body) / 2 * ss
    ImageDraw.Draw(big).rounded_rectangle((off, off, off + body * ss - 1, off + body * ss - 1), radius=radius * ss, fill=255)
    return big.resize((size, size), Image.LANCZOS)


def font(size: int) -> ImageFont.FreeTypeFont:
    f = ImageFont.truetype(str(FONT), size)
    try:
        f.set_variation_by_name("Regular")
    except Exception:
        pass  # use default face when named variations are unavailable
    return f


def parabola(lay: dict, k: float) -> list[tuple[float, float]]:
    vx, vy = lay["vertex"]
    arm, top = lay["arm_x"], lay["arm_top"]
    a = (vy - top) / (arm * arm)
    pts = []
    steps = 240
    for i in range(steps + 1):
        x = vx - arm + 2 * arm * i / steps
        pts.append((x * k, (vy - a * (x - vx) ** 2) * k))
    return pts


def body_art(body_px: int, with_text: bool, with_axis: bool) -> Image.Image:
    """Render the icon body (gradient, axis, parabola, formula) with supersampling."""
    ss = 4 if body_px < 400 else 2
    s = body_px * ss
    k = s / 824
    lay = BIG if with_text else SMALL
    grad = Image.linear_gradient("L").resize((s, s))
    img = Image.composite(Image.new("RGBA", (s, s), BG_BOTTOM + (255,)), Image.new("RGBA", (s, s), BG_TOP + (255,)), grad)
    d = ImageDraw.Draw(img, "RGBA")
    if with_axis:
        x0, x1 = lay["axis_x"]
        y = lay["axis_y"] * k
        d.line([(x0 * k, y), (x1 * k, y)], fill=AXIS, width=max(1, round(lay["axis_w"] * k)))
    pts = parabola(lay, k)
    w = max(1, round(lay["stroke"] * k))
    curve = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    cd = ImageDraw.Draw(curve)
    # Stamp dense circles along the curve so thick strokes stay smooth without polyline joints.
    step = max(0.5, w / 10)
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = max(1, int(((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5 / step))
        for i in range(n + 1):
            x, y = x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n
            cd.ellipse((x - w / 2, y - w / 2, x + w / 2, y + w / 2), fill=CURVE + (255,))
    if lay["glow"]:  # subtle glow under the curve so the line feels dimensional
        glow = curve.filter(ImageFilter.GaussianBlur(lay["glow"] * k))
        glow.putalpha(glow.getchannel("A").point(lambda v: int(v * 0.45)))
        img.alpha_composite(glow)
    img.alpha_composite(curve)
    if with_text:
        # Draw "y = x" and place the superscript "2" separately so monospace spacing stays tight.
        d = ImageDraw.Draw(img, "RGBA")
        size = round(FORMULA_SIZE * k)
        x0, y0 = FORMULA_AT[0] * k, FORMULA_AT[1] * k
        d.text((x0, y0), FORMULA, font=font(size), fill=TEXT + (235,))
        right = d.textbbox((x0, y0), FORMULA, font=font(size))[2]
        d.text((right + 0.05 * size, y0 - 0.08 * size), "2", font=font(round(size * 0.62)), fill=TEXT + (235,))
    return img.resize((body_px, body_px), Image.LANCZOS)


def icon(px: int) -> Image.Image:
    """Compose a px x px macOS icon with rounded mask, drop shadow, and thin light rim."""
    k = px / 1024
    body = round(824 * k)
    art = body_art(body, with_text=px >= 128, with_axis=px >= 64)
    canvas = Image.new("RGBA", (px, px), (0, 0, 0, 0))
    mask = rounded_mask(px, body, 185 * k)
    if px >= 64:  # omit drop shadow at 16 and 32 px so edges stay crisp
        sh = Image.new("RGBA", (px, px), (0, 0, 0, 0))
        sh.putalpha(mask.point(lambda v: int(v * 0.42)))
        sh = sh.filter(ImageFilter.GaussianBlur(14 * k))
        canvas.alpha_composite(sh, (0, round(10 * k)))
    layer = Image.new("RGBA", (px, px), (0, 0, 0, 0))
    off = (px - body) // 2
    layer.paste(art, (off, off))
    layer.putalpha(mask)
    canvas.alpha_composite(layer)
    if px >= 64:  # thin light rim so the dark icon remains visible on a dark Dock
        inner = rounded_mask(px, body - max(2, round(5 * k)), (185 - 2.5) * k)
        rim = ImageChops.subtract(mask, inner).point(lambda v: int(v * 0.16))
        white = Image.new("RGBA", (px, px), (235, 240, 255, 0))
        white.putalpha(rim)
        canvas.alpha_composite(white)
    return canvas


def main() -> int:
    ap = argparse.ArgumentParser(description=(__doc__ or "").split("\n")[0])
    ap.add_argument("--preview", help="Write a contact sheet with 1024 px and small sizes on light and dark backgrounds")
    a = ap.parse_args()
    out = HERE / "AppIcon.iconset"
    out.mkdir(exist_ok=True)
    made: dict[int, Image.Image] = {}
    for pt, scale in SIZES:
        px = pt * scale
        im = made.get(px) or icon(px)
        made[px] = im
        im.save(out / f"icon_{pt}x{pt}{'@2x' if scale == 2 else ''}.png")
    made[1024].save(HERE / "AppIcon-1024.png")
    subprocess.run(["iconutil", "-c", "icns", "-o", str(HERE / "AppIcon.icns"), str(out)], check=True)
    print(f"icon: {HERE / 'AppIcon.icns'} ({(HERE / 'AppIcon.icns').stat().st_size // 1024} KB), sizes: {len(SIZES)}")
    if a.preview:
        if 64 not in made:
            made[64] = icon(64)
        sheet = Image.new("RGB", (1024 + 40 + 2 * 300, 1064), (236, 236, 240))
        sheet.paste(Image.new("RGB", (300, 1064), (30, 30, 34)), (1064 + 300, 0))
        sheet.paste(made[1024], (20, 20), made[1024])
        y = 40
        for px, side, how in ((512, 200, Image.LANCZOS), (128, 128, None), (64, 192, Image.NEAREST),
                              (32, 128, Image.NEAREST), (16, 64, Image.NEAREST)):
            im = made[px]
            show = im if how is None else im.resize((side, side), how)
            for x0 in (1064 + 30, 1064 + 300 + 30):
                sheet.paste(show, (x0, y), show)
            y += side + 20
        sheet.save(a.preview)
        print(f"preview: {a.preview}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
