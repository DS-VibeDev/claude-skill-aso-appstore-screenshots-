#!/usr/bin/env python3
"""
Fast, low-fidelity concept renderer.
Wraps compose.py to produce quick sketches for a single slide idea — same
layout logic, but a visible "SKETCH" watermark and no Gemini enhancement,
so several concepts can be produced and compared cheaply before committing
to a final render.

Usage:
    python sketch.py --idea-name "idea_1" --title "TRACK your REAL progress" \
        --screenshot shot.png --illustration illo.png \
        --outdir screenshots/sketches/slide_02
"""

import argparse
import os
from PIL import Image, ImageDraw, ImageFont

from compose import compose, FONT_PATH


def watermark(path):
    img = Image.open(path).convert("RGBA")
    draw = ImageDraw.Draw(img)
    font = ImageFont.truetype(FONT_PATH, max(28, img.width // 22))
    label = "SKETCH"
    pad = 16
    bbox = draw.textbbox((0, 0), label, font=font)
    w, h = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.rectangle([0, 0, w + pad * 2, h + pad * 2], fill=(0, 0, 0, 180))
    draw.text((pad, pad - bbox[1]), label, font=font, fill=(255, 80, 80, 255))
    img.convert("RGB").save(path, "PNG")


def main():
    p = argparse.ArgumentParser(description="Render a quick low-fi concept sketch")
    p.add_argument("--idea-name", required=True, help="e.g. idea_1")
    p.add_argument("--outdir", required=True, help="Directory for this slide's sketches")
    p.add_argument("--title", required=True, help="Mixed-case title: CAPS=large, lowercase=small")
    p.add_argument("--screenshot", required=True)
    p.add_argument("--bg", default="#172111")
    p.add_argument("--text", default="white")
    p.add_argument("--canvas-w", type=int, default=1290)
    p.add_argument("--canvas-h", type=int, default=2796)
    p.add_argument("--bg-gradient", nargs=2, metavar=("TOP", "BOTTOM"), default=None)
    p.add_argument("--bg-image", default=None)
    p.add_argument("--bg-image-fit", choices=["cover", "contain"], default="cover")
    p.add_argument("--bg-blur", type=int, default=0)
    p.add_argument("--bg-overlay-opacity", type=float, default=0.0)
    p.add_argument("--illustration", default=None)
    p.add_argument("--illustration-position", choices=["left", "right", "behind-device"], default="right")
    p.add_argument("--illustration-opacity", type=float, default=1.0)
    p.add_argument("--illustration-scale", type=float, default=0.55)
    args = p.parse_args()

    os.makedirs(args.outdir, exist_ok=True)
    out_path = os.path.join(args.outdir, f"{args.idea_name}.png")

    compose(
        args.title, args.screenshot, out_path,
        bg_hex=args.bg, text_color=args.text, canvas_w=args.canvas_w, canvas_h=args.canvas_h,
        bg_gradient=tuple(args.bg_gradient) if args.bg_gradient else None,
        bg_image=args.bg_image, bg_image_fit=args.bg_image_fit, bg_blur=args.bg_blur,
        bg_overlay_opacity=args.bg_overlay_opacity,
        illustration=args.illustration, illustration_position=args.illustration_position,
        illustration_opacity=args.illustration_opacity, illustration_scale=args.illustration_scale,
    )
    watermark(out_path)
    print(f"SKETCH {out_path}")


if __name__ == "__main__":
    main()
