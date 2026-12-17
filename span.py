#!/usr/bin/env python3
"""
Connected-canvas ("spanning") renderer.
Renders 2+ slides as one wide continuous canvas — so a background, an
illustration, or a decorative object can bleed across the seam between
slides — then slices it back into individual store-ready PNGs.

Rule of thumb (see themes.py / SKILL.md): only background/illustration may
bleed across a seam (10-30%, up to 40% for pure decoration). Each device +
its title stay fully inside their own slide, so every exported PNG still
reads as a standalone screenshot.

Usage:
    python span.py \
      --bg-gradient "#172111" "#0B140A" --bg-image assets/illustrations/skyline.png \
      --slide "TRACK your REAL progress|screenshots/raw/progress.png" \
      --slide "SEE how far you've COME|screenshots/raw/progress2.png" \
      --outdir screenshots/final --prefix 04_progress
"""

import argparse
import os

from PIL import Image, ImageDraw, ImageFont

from compose import (
    build_background, paste_illustration, parse_segments, fit_font, measure_segment, draw_segment,
    FONT_PATH, FRAME_PATH,
    DEVICE_W_BASE, BEZEL_BASE, SCREEN_CORNER_R_BASE, DEVICE_Y_BASE,
    TOP_PADDING_BASE, TEXT_DEVICE_GAP_BASE, SEG_GAP_BASE,
    LARGE_SIZE_MAX, LARGE_SIZE_MIN, SMALL_SIZE_MAX, SMALL_SIZE_MIN, LINE_GAP_BASE,
)


def render_span(slides, outdir, prefix, canvas_w=1290, canvas_h=2796, bg_hex="#172111", text_color="white",
                 bg_gradient=None, bg_image=None, bg_blur=0, bg_overlay_opacity=0.0,
                 illustration=None, illustration_position="behind-device"):
    n = len(slides)
    total_w = canvas_w * n

    # 1. One continuous background across the full span width.
    wide = build_background(total_w, canvas_h, bg_hex, bg_gradient=bg_gradient, bg_image=bg_image,
                             bg_image_fit="cover", bg_blur=bg_blur, bg_overlay_opacity=bg_overlay_opacity)
    wide = paste_illustration(wide, illustration, position=illustration_position, scale=0.9)

    scale = canvas_w / 1290
    device_w = int(DEVICE_W_BASE * scale)
    device_y = int(DEVICE_Y_BASE * scale)
    bezel = int(BEZEL_BASE * scale)
    screen_w = device_w - 2 * bezel
    screen_corner_r = int(SCREEN_CORNER_R_BASE * scale)
    top_pad = int(TOP_PADDING_BASE * scale)
    txt_gap = int(TEXT_DEVICE_GAP_BASE * scale)
    seg_gap = int(SEG_GAP_BASE * scale)
    line_gap = int(LINE_GAP_BASE * scale)
    max_w = int(canvas_w * 0.88)
    large_max, large_min = int(LARGE_SIZE_MAX * scale), int(LARGE_SIZE_MIN * scale)
    small_max, small_min = int(SMALL_SIZE_MAX * scale), int(SMALL_SIZE_MIN * scale)

    frame_template = Image.open(FRAME_PATH).convert("RGBA")
    frame_scaled = frame_template.resize((device_w, int(frame_template.height * scale)), Image.LANCZOS)

    for i, (title, screenshot_path) in enumerate(slides):
        x_offset = i * canvas_w
        cx = x_offset + canvas_w // 2

        segments = parse_segments(title)
        fonts = [fit_font(text, max_w, large_max, large_min) if is_large
                 else fit_font(text, max_w, small_max, small_min) for text, is_large in segments]

        total_h = 0
        for j, ((text, _), font) in enumerate(zip(segments, fonts)):
            total_h += measure_segment(text, font, max_w, line_gap)
            if j < len(segments) - 1:
                total_h += seg_gap
        available = device_y - txt_gap - top_pad
        text_start_y = top_pad + max(0, (available - total_h) // 2)

        # Text is drawn relative to this slide's segment only (stays standalone).
        segment_layer = Image.new("RGBA", (canvas_w, canvas_h), (0, 0, 0, 0))
        seg_draw = ImageDraw.Draw(segment_layer)
        y = text_start_y
        for j, ((text, _), font) in enumerate(zip(segments, fonts)):
            y = draw_segment(seg_draw, canvas_w // 2, y, text, font, max_w, line_gap, text_color)
            if j < len(segments) - 1:
                y += seg_gap
        wide.alpha_composite(segment_layer, (x_offset, 0))

        # Screenshot + device frame, centered within this slide's segment.
        device_x = x_offset + (canvas_w - device_w) // 2
        screen_x = device_x + bezel
        screen_y = device_y + bezel

        shot = Image.open(screenshot_path).convert("RGBA")
        shot = shot.resize((screen_w, int(shot.height * screen_w / shot.width)), Image.LANCZOS)
        screen_h = canvas_h - screen_y + 500

        mask = Image.new("L", wide.size, 0)
        ImageDraw.Draw(mask).rounded_rectangle(
            [screen_x, screen_y, screen_x + screen_w, screen_y + screen_h], radius=screen_corner_r, fill=255)
        scr_layer = Image.new("RGBA", wide.size, (0, 0, 0, 0))
        ImageDraw.Draw(scr_layer).rounded_rectangle(
            [screen_x, screen_y, screen_x + screen_w, screen_y + screen_h], radius=screen_corner_r, fill=(0, 0, 0, 255))
        scr_layer.paste(shot, (screen_x, screen_y))
        scr_layer.putalpha(mask)
        wide.alpha_composite(scr_layer)

        frame_layer = Image.new("RGBA", wide.size, (0, 0, 0, 0))
        frame_layer.paste(frame_scaled, (device_x, device_y))
        wide.alpha_composite(frame_layer)

    # 2. Slice back into individual store-ready PNGs.
    os.makedirs(outdir, exist_ok=True)
    outputs = []
    for i in range(n):
        crop = wide.crop((i * canvas_w, 0, (i + 1) * canvas_w, canvas_h)).convert("RGB")
        out_path = os.path.join(outdir, f"{prefix}_{i+1}.png")
        crop.save(out_path, "PNG")
        outputs.append(out_path)
        print(f"OK {out_path} ({canvas_w}x{canvas_h})")
    return outputs


def main():
    p = argparse.ArgumentParser(description="Render slides spanning a continuous background across a seam")
    p.add_argument("--bg", default="#172111")
    p.add_argument("--text", default="white")
    p.add_argument("--canvas-w", type=int, default=1290)
    p.add_argument("--canvas-h", type=int, default=2796)
    p.add_argument("--bg-gradient", nargs=2, metavar=("TOP", "BOTTOM"), default=None)
    p.add_argument("--bg-image", default=None, help="Illustration/photo that bleeds continuously across all slides")
    p.add_argument("--bg-blur", type=int, default=0)
    p.add_argument("--bg-overlay-opacity", type=float, default=0.0)
    p.add_argument("--illustration", default=None, help="Optional decorative object spanning behind the devices")
    p.add_argument("--slide", action="append", required=True,
                    help="TITLE|screenshot_path — repeat for each slide, in left-to-right order")
    p.add_argument("--outdir", required=True)
    p.add_argument("--prefix", required=True, help="Output filename prefix, e.g. 04_progress -> 04_progress_1.png")
    args = p.parse_args()

    slides = []
    for s in args.slide:
        title, shot = s.rsplit("|", 1)
        slides.append((title, shot))

    render_span(
        slides, args.outdir, args.prefix, args.canvas_w, args.canvas_h, args.bg, args.text,
        bg_gradient=tuple(args.bg_gradient) if args.bg_gradient else None,
        bg_image=args.bg_image, bg_blur=args.bg_blur, bg_overlay_opacity=args.bg_overlay_opacity,
        illustration=args.illustration,
    )


if __name__ == "__main__":
    main()
