#!/usr/bin/env python3
"""
App Store / Google Play Screenshot Composer
Supports mixed-typography titles: CAPS words render large, lowercase render small.
Text block is vertically centered above the device frame.
"""

import argparse
import os
from PIL import Image, ImageDraw, ImageFont, ImageChops, ImageFilter

# ── Canvas defaults ──────────────────────────────────────────────────
CANVAS_W = 1290
CANVAS_H = 2796

# ── Device template constants ────────────────────────────────────────
DEVICE_W_BASE    = 1030
BEZEL_BASE       = 15
SCREEN_CORNER_R_BASE = 62
DEVICE_Y_BASE    = 720

# ── Layout ───────────────────────────────────────────────────────────
TOP_PADDING_BASE     = 20
TEXT_DEVICE_GAP_BASE = 15
SEG_GAP_BASE         = 22

# ── Typography ───────────────────────────────────────────────────────
LARGE_SIZE_MAX = 220
LARGE_SIZE_MIN = 60
SMALL_SIZE_MAX = 88
SMALL_SIZE_MIN = 40
LINE_GAP_BASE  = 28

FONT_PATH  = "C:/Windows/Fonts/arialbd.ttf"
FRAME_PATH = os.path.join(os.path.dirname(__file__), "assets", "device_frame.png")


def hex_to_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i : i + 2], 16) for i in (0, 2, 4))


def make_gradient(size, color_top, color_bottom):
    w, h = size
    top = hex_to_rgb(color_top)
    bottom = hex_to_rgb(color_bottom)
    grad = Image.new("RGB", (1, h))
    for y in range(h):
        t = y / max(h - 1, 1)
        px = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        grad.putpixel((0, y), px)
    return grad.resize((w, h))


def build_background(canvas_w, canvas_h, bg_hex, bg_gradient=None, bg_image=None,
                      bg_image_fit="cover", bg_blur=0, bg_overlay_opacity=0.0):
    """Layer 1: solid colour / gradient, optionally topped with a background
    image (illustration/photo) that is blurred and/or dimmed with an overlay
    so foreground text and device stay legible."""
    if bg_gradient:
        top, bottom = bg_gradient
        canvas = make_gradient((canvas_w, canvas_h), top, bottom).convert("RGBA")
    else:
        canvas = Image.new("RGBA", (canvas_w, canvas_h), (*hex_to_rgb(bg_hex), 255))

    if bg_image:
        img = Image.open(bg_image).convert("RGBA")
        if bg_image_fit == "cover":
            scale = max(canvas_w / img.width, canvas_h / img.height)
            new_w, new_h = int(img.width * scale), int(img.height * scale)
            img = img.resize((new_w, new_h), Image.LANCZOS)
            x = (canvas_w - new_w) // 2
            y = (canvas_h - new_h) // 2
            img = img.crop((-x, -y, canvas_w - x, canvas_h - y))
        else:  # "contain"
            scale = min(canvas_w / img.width, canvas_h / img.height)
            new_w, new_h = int(img.width * scale), int(img.height * scale)
            img = img.resize((new_w, new_h), Image.LANCZOS)
            layer = Image.new("RGBA", (canvas_w, canvas_h), (0, 0, 0, 0))
            layer.paste(img, ((canvas_w - new_w) // 2, (canvas_h - new_h) // 2))
            img = layer

        if bg_blur > 0:
            img = img.filter(ImageFilter.GaussianBlur(bg_blur))

        canvas = Image.alpha_composite(canvas, img.resize((canvas_w, canvas_h)))

        if bg_overlay_opacity > 0:
            overlay = Image.new("RGBA", (canvas_w, canvas_h), (*hex_to_rgb(bg_hex), int(255 * bg_overlay_opacity)))
            canvas = Image.alpha_composite(canvas, overlay)

    return canvas


def paste_illustration(canvas, illustration_path, position="right", opacity=1.0, scale=0.55):
    """Layer 2: a decorative side illustration, composited above the background
    but below the device frame and text. `position` is 'left' | 'right' | 'behind-device'."""
    if not illustration_path:
        return canvas
    canvas_w, canvas_h = canvas.size
    illo = Image.open(illustration_path).convert("RGBA")
    target_h = int(canvas_h * scale)
    ratio = target_h / illo.height
    illo = illo.resize((int(illo.width * ratio), target_h), Image.LANCZOS)

    if opacity < 1.0:
        alpha = illo.getchannel("A").point(lambda a: int(a * opacity))
        illo.putalpha(alpha)

    layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    y = (canvas_h - illo.height) // 2
    if position == "left":
        x = -illo.width // 4
    elif position == "behind-device":
        x = (canvas_w - illo.width) // 2
    else:  # right
        x = canvas_w - illo.width + illo.width // 4
    layer.paste(illo, (x, y), illo)
    return Image.alpha_composite(canvas, layer)


def is_caps_word(word):
    letters = [c for c in word if c.isalpha()]
    return len(letters) > 0 and all(c.isupper() for c in letters)


def parse_segments(title):
    """Split title into [(text, is_large), ...] grouping consecutive same-case words."""
    words = title.split()
    segments = []
    cur_words = []
    cur_large = None
    for w in words:
        large = is_caps_word(w)
        if cur_large is None:
            cur_large = large
        if large == cur_large:
            cur_words.append(w)
        else:
            segments.append((" ".join(cur_words), cur_large))
            cur_words = [w]
            cur_large = large
    if cur_words:
        segments.append((" ".join(cur_words), cur_large))
    return segments


def fit_font(text, max_w, size_max, size_min):
    """Largest font where the longest word in text fits in one line."""
    longest = max(text.split(), key=len)
    dummy = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    for size in range(int(size_max), int(size_min) - 1, -2):
        font = ImageFont.truetype(FONT_PATH, size)
        bbox = dummy.textbbox((0, 0), longest, font=font)
        if (bbox[2] - bbox[0]) <= max_w:
            return font
    return ImageFont.truetype(FONT_PATH, int(size_min))


def word_wrap(text, font, max_w):
    dummy = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    words = text.split()
    lines, cur = [], ""
    for w in words:
        test = f"{cur} {w}".strip()
        if dummy.textlength(test, font=font) <= max_w:
            cur = test
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def measure_segment(text, font, max_w, line_gap):
    lines = word_wrap(text, font, max_w)
    dummy = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    h = 0
    for i, line in enumerate(lines):
        bbox = dummy.textbbox((0, 0), line, font=font)
        h += bbox[3] - bbox[1]
        if i < len(lines) - 1:
            h += line_gap
    return h


def draw_segment(draw, cx, y, text, font, max_w, line_gap, color):
    lines = word_wrap(text, font, max_w)
    for i, line in enumerate(lines):
        bbox = draw.textbbox((0, 0), line, font=font)
        h = bbox[3] - bbox[1]
        draw.text((cx, y - bbox[1]), line, fill=color, font=font, anchor="mt")
        y += h
        if i < len(lines) - 1:
            y += line_gap
    return y


def compose(title, screenshot_path, output_path,
            bg_hex="#172111", text_color="white",
            canvas_w=CANVAS_W, canvas_h=CANVAS_H,
            large_max=LARGE_SIZE_MAX, small_max=SMALL_SIZE_MAX,
            line_gap_base=LINE_GAP_BASE, seg_gap_base=SEG_GAP_BASE,
            top_pad_base=TOP_PADDING_BASE, txt_gap_base=TEXT_DEVICE_GAP_BASE,
            bg_gradient=None, bg_image=None, bg_image_fit="cover", bg_blur=0, bg_overlay_opacity=0.0,
            illustration=None, illustration_position="right", illustration_opacity=1.0, illustration_scale=0.55):

    scale  = canvas_w / 1290
    cx     = canvas_w // 2

    # Scale layout
    device_w        = int(DEVICE_W_BASE * scale)
    device_y        = int(DEVICE_Y_BASE * scale)
    bezel           = int(BEZEL_BASE * scale)
    screen_w        = device_w - 2 * bezel
    screen_corner_r = int(SCREEN_CORNER_R_BASE * scale)
    top_pad         = int(top_pad_base * scale)
    txt_gap         = int(txt_gap_base * scale)
    seg_gap         = int(seg_gap_base * scale)
    line_gap        = int(line_gap_base * scale)
    max_w           = int(canvas_w * 0.88)

    large_max = int(large_max * scale)
    large_min = int(LARGE_SIZE_MIN * scale)
    small_max = int(small_max * scale)
    small_min = int(SMALL_SIZE_MIN * scale)

    # ── 1. Parse title into segments ─────────────────────────────────
    segments = parse_segments(title)

    # ── 2. Fit fonts for each segment ────────────────────────────────
    fonts = []
    for text, is_large in segments:
        if is_large:
            fonts.append(fit_font(text, max_w, large_max, large_min))
        else:
            fonts.append(fit_font(text, max_w, small_max, small_min))

    # ── 3. Measure total text block height ───────────────────────────
    total_h = 0
    for i, ((text, is_large), font) in enumerate(zip(segments, fonts)):
        total_h += measure_segment(text, font, max_w, line_gap)
        if i < len(segments) - 1:
            total_h += seg_gap

    # ── 4. Vertically center in space above device ───────────────────
    available = device_y - txt_gap - top_pad
    text_start_y = top_pad + max(0, (available - total_h) // 2)

    # ── 5. Background layer (colour/gradient + optional image) + illustration
    canvas = build_background(canvas_w, canvas_h, bg_hex, bg_gradient=bg_gradient, bg_image=bg_image,
                               bg_image_fit=bg_image_fit, bg_blur=bg_blur, bg_overlay_opacity=bg_overlay_opacity)
    canvas = paste_illustration(canvas, illustration, position=illustration_position,
                                 opacity=illustration_opacity, scale=illustration_scale)
    draw   = ImageDraw.Draw(canvas)

    y = text_start_y
    for i, ((text, is_large), font) in enumerate(zip(segments, fonts)):
        y = draw_segment(draw, cx, y, text, font, max_w, line_gap, text_color)
        if i < len(segments) - 1:
            y += seg_gap

    # ── 6. Screenshot inside device screen ───────────────────────────
    device_x = (canvas_w - device_w) // 2
    screen_x = device_x + bezel
    screen_y = device_y + bezel
    screen_h = canvas_h - screen_y + 500

    shot = Image.open(screenshot_path).convert("RGBA")
    shot = shot.resize((screen_w, int(shot.height * screen_w / shot.width)), Image.LANCZOS)

    scr_mask = Image.new("L", canvas.size, 0)
    ImageDraw.Draw(scr_mask).rounded_rectangle(
        [screen_x, screen_y, screen_x + screen_w, screen_y + screen_h],
        radius=screen_corner_r, fill=255,
    )
    scr_layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    ImageDraw.Draw(scr_layer).rounded_rectangle(
        [screen_x, screen_y, screen_x + screen_w, screen_y + screen_h],
        radius=screen_corner_r, fill=(0, 0, 0, 255),
    )
    scr_layer.paste(shot, (screen_x, screen_y))
    scr_layer.putalpha(scr_mask)
    canvas = Image.alpha_composite(canvas, scr_layer)

    # ── 7. Device frame ──────────────────────────────────────────────
    frame = Image.open(FRAME_PATH).convert("RGBA")
    frame = frame.resize((device_w, int(frame.height * scale)), Image.LANCZOS)
    frame_layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    frame_layer.paste(frame, (device_x, device_y))
    canvas = Image.alpha_composite(canvas, frame_layer)

    # ── 8. Save ──────────────────────────────────────────────────────
    canvas.convert("RGB").save(output_path, "PNG")
    print(f"OK {output_path} ({canvas_w}x{canvas_h})")


def main():
    p = argparse.ArgumentParser(description="Compose App Store / Google Play screenshot")
    p.add_argument("--title",      required=True,  help="Mixed-case title: CAPS=large, lowercase=small")
    p.add_argument("--screenshot", required=True,  help="Simulator screenshot path")
    p.add_argument("--output",     required=True,  help="Output file path")
    p.add_argument("--bg",         default="#172111", help="Background hex colour")
    p.add_argument("--text",       default="white",   help="Text colour (name or hex)")
    p.add_argument("--canvas-w",   type=int,   default=CANVAS_W,        help="Canvas width px")
    p.add_argument("--canvas-h",   type=int,   default=CANVAS_H,        help="Canvas height px")
    p.add_argument("--large-max",  type=int,   default=LARGE_SIZE_MAX,  help="Max large font size (base 1290px)")
    p.add_argument("--small-max",  type=int,   default=SMALL_SIZE_MAX,  help="Max small font size (base 1290px)")
    p.add_argument("--line-gap",   type=int,   default=LINE_GAP_BASE,   help="Line gap within a segment")
    p.add_argument("--seg-gap",    type=int,   default=SEG_GAP_BASE,    help="Gap between large/small segments")
    p.add_argument("--top-pad",    type=int,   default=TOP_PADDING_BASE, help="Top padding above text block")
    p.add_argument("--txt-gap",    type=int,   default=TEXT_DEVICE_GAP_BASE, help="Gap between text and device")
    p.add_argument("--bg-gradient", nargs=2, metavar=("TOP", "BOTTOM"), default=None,
                    help="Two hex colours for a top-to-bottom gradient background, e.g. #172111 #0B140A")
    p.add_argument("--bg-image", default=None, help="Background illustration/photo path (behind device, blurred/dimmed)")
    p.add_argument("--bg-image-fit", choices=["cover", "contain"], default="cover")
    p.add_argument("--bg-blur", type=int, default=0, help="Gaussian blur radius applied to --bg-image")
    p.add_argument("--bg-overlay-opacity", type=float, default=0.0, help="0-1 tint of --bg over --bg-image for legibility")
    p.add_argument("--illustration", default=None, help="Side decorative illustration path")
    p.add_argument("--illustration-position", choices=["left", "right", "behind-device"], default="right")
    p.add_argument("--illustration-opacity", type=float, default=1.0)
    p.add_argument("--illustration-scale", type=float, default=0.55, help="Illustration height as fraction of canvas height")
    args = p.parse_args()

    compose(args.title, args.screenshot, args.output,
            args.bg, args.text, args.canvas_w, args.canvas_h,
            args.large_max, args.small_max,
            args.line_gap, args.seg_gap, args.top_pad, args.txt_gap,
            bg_gradient=tuple(args.bg_gradient) if args.bg_gradient else None,
            bg_image=args.bg_image, bg_image_fit=args.bg_image_fit, bg_blur=args.bg_blur,
            bg_overlay_opacity=args.bg_overlay_opacity,
            illustration=args.illustration, illustration_position=args.illustration_position,
            illustration_opacity=args.illustration_opacity, illustration_scale=args.illustration_scale)


if __name__ == "__main__":
    main()
