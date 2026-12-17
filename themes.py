#!/usr/bin/env python3
"""
Theme presets for App Store / Google Play screenshot generation.
A theme bundles background treatment, text colour, and device framing style
so a whole screenshot set stays visually consistent while still varying.

Usage (from other scripts):
    from themes import THEMES, get_theme
    theme = get_theme("dark-bold")
"""

THEMES = {
    "dark-bold": {
        "bg_color": "#172111",
        "bg_gradient": None,
        "text_color": "white",
        "accent_color": "#70E236",
        "device_style": "floating",       # floating | full-bezel | bezelless
        "illustration_opacity": 0.9,
    },
    "warm-editorial": {
        "bg_color": "#F0FBE8",
        "bg_gradient": None,
        "text_color": "#172121",
        "accent_color": "#388E3C",
        "device_style": "full-bezel",
        "illustration_opacity": 0.85,
    },
    "gradient-depth": {
        "bg_color": "#172111",
        "bg_gradient": ["#172111", "#0B140A"],   # top -> bottom
        "text_color": "white",
        "accent_color": "#70E236",
        "device_style": "floating",
        "illustration_opacity": 1.0,
    },
    "mono-contrast": {
        "bg_color": "#0B0F08",
        "bg_gradient": None,
        "text_color": "#70E236",
        "accent_color": "white",
        "device_style": "bezelless",
        "illustration_opacity": 0.7,
    },
}

DEFAULT_THEME = "dark-bold"


def get_theme(name):
    if name not in THEMES:
        raise ValueError(f"Unknown theme '{name}'. Available: {', '.join(THEMES)}")
    return THEMES[name]


# ── Layout rhythm rules (consulted during the Content & Concept Plan phase) ──
LAYOUTS = [
    "hero",             # centered headline + bottom-anchored device
    "device-top",       # device above caption
    "two-devices",      # front/back phone layering
    "no-device",        # standalone headline / illustration only (sparse use)
    "split",             # caption one side, device other side
    "span",              # spans across 2 adjacent slides (see span.py)
]

NARRATIVE_ARC = [
    "hero",          # slide 1: main benefit
    "differentiator",  # slide 2: what makes it different
    "feature",        # slide 3+: core features, most important first
    "trust",          # second-to-last: social proof / trust signal
    "wall",           # last: feature mosaic or wide illustration, not another single hero
]


def check_layout_rhythm(layouts):
    """Return a list of warnings if the same layout repeats back-to-back."""
    warnings = []
    for i in range(1, len(layouts)):
        if layouts[i] == layouts[i - 1]:
            warnings.append(f"Slide {i} and {i+1} both use layout '{layouts[i]}' — vary for rhythm.")
    return warnings
