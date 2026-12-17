# Claude Code Skill — ASO App Store Screenshots

A Claude Code skill that generates professional App Store and Google Play screenshots directly from your app's codebase and simulator screenshots.

## What it does

0. **Memory Check** — resumes saved progress
1. **Benefit Discovery** — analyzes your codebase to identify 3–5 core benefits that drive downloads
2. **Screenshot Pairing** — matches simulator screenshots to benefits, flags spanning candidates
3. **Content & Concept Plan** — full-set plan: real screenshot + written concept (background/layout/theme) per slide
4. **Illustration Concepts** — proposes AI-generated illustration ideas per slide, based on that slide's actual content
5. **Sketch Review** — quick low-fi layout options (`sketch.py`) to choose from before committing
6. **Final Generation** — layered composites (`compose.py`/`span.py`) + optional Gemini MCP polish
7. **Showcase** — assembles the finished set into a preview strip (`showcase.py`)

See `.claude/commands/aso-appstore-screenshots.md` for the full phase-by-phase workflow.

### Layered composition

`compose.py` now composites in layers: background (solid/gradient/image with
blur + tint) → optional side illustration → device frame → text. `span.py`
renders 2+ slides on one continuous canvas so a background or illustration
can bleed across the seam, then slices them back into individual PNGs.
`sketch.py` wraps `compose.py` for fast, watermarked concept drafts.

## Output

- App Store (iPhone 6.7"): **1290 × 2796px**
- Google Play (Phone): **1080 × 1920px**
- Final PNGs saved to `screenshots/final/` — ready to upload

## Requirements

- Python 3.x
- Pillow: `pip install pillow`
- Gemini MCP (optional, for AI polish): [@houtini/gemini-mcp](https://github.com/houtini/gemini-mcp)
- A font — Arial Bold ships with Windows (`C:/Windows/Fonts/arialbd.ttf`); SF Pro Display Black on macOS (`/Library/Fonts/SF-Pro-Display-Black.otf`)

## Setup

```bash
# 1. Clone into your project or globally
git clone https://github.com/DS-VibeDev/claude-skill-aso-appstore-screenshots

# 2. Copy scripts to your project root
cp compose.py generate_frame.py showcase.py sketch.py span.py themes.py /your/project/

# 3. Generate device frame (run once)
python generate_frame.py

# 4. Place simulator screenshots in screenshots/

# 5. Run the skill in Claude Code
/aso-appstore-screenshots
```

## Usage

### App Store (1290×2796)
```bash
python compose.py \
  --bg "#172111" --text "white" \
  --verb "DISCOVER" --desc "YOUR PROCRASTINATION TYPE" \
  --screenshot screenshots/my_screen.png \
  --output screenshots/final/01.png
```

### Google Play (1080×1920)
```bash
python compose.py \
  --bg "#172111" --text "white" \
  --verb "DISCOVER" --desc "YOUR PROCRASTINATION TYPE" \
  --screenshot screenshots/my_screen.png \
  --output screenshots/final/01_gplay.png \
  --canvas-w 1080 --canvas-h 1920
```

### Showcase preview
```bash
python showcase.py \
  --screenshots screenshots/final/01.png screenshots/final/02.png screenshots/final/03.png \
  --output screenshots/final/showcase.png
```

## Google Play specs

| Device | Portrait | Landscape |
|--------|----------|-----------|
| Phone | 1080×1920 | 1920×1080 |
| 7" Tablet | 1200×1920 | 1920×1200 |
| 10" Tablet | 1800×2560 | 2560×1800 |
| Android TV | — | 1920×1080 |
| Wear OS | 384×384 | — |

- Format: JPEG or 24-bit PNG (no alpha)
- Max file size: 8 MB
- Quantity: 2–8 per device type
- Feature Graphic: 1024×500px
- App Icon: 512×512px (32-bit PNG)

## Font path

Update `FONT_PATH` in `compose.py` and `showcase.py` to match your OS:

```python
# Windows
FONT_PATH = "C:/Windows/Fonts/arialbd.ttf"

# macOS
FONT_PATH = "/Library/Fonts/SF-Pro-Display-Black.otf"
```
