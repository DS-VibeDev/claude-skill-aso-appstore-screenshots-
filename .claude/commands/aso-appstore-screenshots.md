# ASO App Store Screenshots Skill

A structured, multi-phase process for generating high-converting, visually
designed App Store and Google Play screenshots directly from an app's
codebase and simulator screenshots — with layered backgrounds, AI-suggested
illustrations, and a sketch-before-final review loop at every stage.

## Core Workflow

0. **Memory Check** — resume saved progress if available
1. **Benefit Discovery** — analyze codebase, draft 3-5 core benefits with action verbs
2. **Screenshot Pairing** — collect simulator screenshots, assess quality, pair with benefits, flag spanning candidates
3. **Content & Concept Plan** — for every slide at once: real screenshot + text description of background/layout/theme/spanning — approved as one whole set
4. **Illustration Concepts** — per slide (only where needed): 2-3 text proposals for a generated illustration, based on that slide's actual screenshot content
5. **Sketch Review** — per slide: 2-3 low-fi rendered layout options using the chosen illustration direction
6. **Final Generation** — layered compose/span render + Gemini enhance + platform-exact post-processing
7. **Showcase** — assemble the finished set into a preview strip

Nothing proceeds to the next phase until the current one is explicitly
approved by the user. Phase 3 in particular is a full-set checkpoint —
do not silently trickle individual slides forward.

## Key Principles

- **Action-first copy**: "UNDERSTAND YOUR TYPE" beats "LEARN ABOUT PROCRASTINATION"
- **User perspective**: frame benefits as what the downloader gains, not technical features
- **Screenshots as ads, not documentation** — one idea per slide, thumbnail-readable
- **Backgrounds are designed surfaces, never plain white** — colour block, gradient, or illustration
- **Layout rhythm**: never repeat the same layout on two consecutive slides (see `themes.py: LAYOUTS`, `check_layout_rhythm`)
- **Narrative arc**: slide 1 = hero benefit, slide 2 = differentiator, slides 3+ = features (most important first), second-to-last = trust signal, last = feature wall/mosaic (never another single hero)
- **Standalone test**: every exported PNG must read as a complete ad on its own — even spanning slides, only background/illustration bleeds across the seam (10-30%, up to 40% for pure decoration); text and device frame always stay inside their own slide
- **Visual consistency**: theme chosen in Phase 3 (see `themes.py: THEMES`) applies across the whole set unless a slide intentionally inverts for contrast

## Generation Technical Details

**App Store Dimensions** (strict): iPhone 6.7" — 1290 × 2796px
**Google Play Dimensions**: Phone portrait 1080 × 1920px (pass `--canvas-w 1080 --canvas-h 1920` to any script)

**Google Play Technical Rules**:
- Format: JPEG or 24-bit PNG (no alpha), max 8 MB
- Quantity: 2-8 per device type
- Feature Graphic: 1024 × 500px · App Icon: 512 × 512px (32-bit PNG)

**Brand colour for Focumi**: `#172111` (dark green) background, white text, `#70E236` accent — matches `themes.py: THEMES["dark-bold"]`.

## Phase 0: Memory Check

Check `C:/Users/Dim/.claude/projects/D--Dwork-Projects-AntiProcrast-unfog/memory/` for `aso_progress.md`. If found, summarize saved progress (which phase, what's approved) and ask which phase to resume from or whether to restart.

## Phase 1: Benefit Discovery

1. Read `src/locales/en.json`, `CLAUDE.md`, `src/data/exercises.ts`
2. Identify 3-5 core benefits: **action verb** (1-2 words, ALL CAPS) + **descriptor** (3-6 words, ALL CAPS) + **target screen**
3. Present for approval/edits
4. Save to `aso_progress.md`

## Phase 2: Screenshot Pairing

Raw screenshots live in `screenshots/raw/` (simulator captures).

1. List all PNGs, assess each: **Great** / **Usable** / **Retake needed**
2. Pair each approved benefit with its best screenshot
3. Flag pairs that are natural **spanning candidates** — e.g. a before/after, a continuous timeline, or a benefit big enough to want two slides (see `span.py`)
4. Confirm with user, update `aso_progress.md`

## Phase 3: Content & Concept Plan

For **all slides at once** (this is a single checkpoint, not per-slide):

1. For each slide: show the real paired screenshot + a written concept —
   background treatment (theme from `themes.py`, colour/gradient/illustration),
   layout (`themes.py: LAYOUTS`), whether it spans 2 slides, and its role in
   the narrative arc.
2. Run `themes.py: check_layout_rhythm()` mentally/manually against the
   proposed layout sequence — flag and fix any back-to-back repeats.
3. Present the **whole plan** as one table/list for approval before touching
   any illustration or render.
4. Save the approved plan to `aso_progress.md`.

## Phase 4: Illustration Concepts

Only for slides whose Phase 3 plan calls for an illustration:

1. Look at that slide's real screenshot + its Phase 3 description.
2. Propose 2-3 concrete illustration ideas (subject, style, placement —
   side/behind-device/spanning) that reflect what's actually on that screen,
   not generic decoration.
3. On approval, generate the chosen illustration via `mcp__gemini-mcp__generate_image`
   (or pick a matching asset from `assets/illustrations/` if one already fits).
4. Save the chosen illustration path/prompt per slide to `aso_progress.md`.

## Phase 5: Sketch Review

Per slide, using the approved concept + illustration:

1. Render 2-3 quick low-fi options with `sketch.py` into `screenshots/sketches/{slide_id}/`:
   ```bash
   python sketch.py --idea-name idea_1 --outdir screenshots/sketches/02_track \
     --bg "#172111" --bg-gradient "#172111" "#0B140A" \
     --verb "TRACK" --desc "YOUR REAL PROGRESS" \
     --screenshot screenshots/raw/progress.png \
     --illustration screenshots/illustrations/02_track.png --illustration-position right
   ```
2. Send the sketches to the user, get a choice or revision request
3. Record the chosen sketch's parameters in `aso_progress.md`
4. Repeat for the next slide — only move to Phase 6 once every slide has an approved sketch (again, a full-set checkpoint keeps the set consistent)

## Phase 6: Final Generation

### Step 1 — Generate device frame (run once)
```bash
python generate_frame.py
```

### Step 2 — Render each approved sketch at full quality
Non-spanning slide:
```bash
python compose.py --bg "#172111" --bg-gradient "#172111" "#0B140A" \
  --verb "TRACK" --desc "YOUR REAL PROGRESS" \
  --screenshot screenshots/raw/progress.png \
  --illustration screenshots/illustrations/02_track.png --illustration-position right \
  --output screenshots/final/02_track.png
```
Spanning slide pair:
```bash
python span.py --bg "#172111" --bg-image screenshots/illustrations/spanning_bg.png \
  --slide "TRACK|YOUR REAL PROGRESS|screenshots/raw/progress.png" \
  --slide "SEE|HOW FAR YOU'VE COME|screenshots/raw/progress2.png" \
  --outdir screenshots/final --prefix 04_progress
```

### Step 3 — Enhance with Gemini MCP
Use `mcp__gemini-mcp__edit_image` on each `screenshots/final/*.png`:
- Photorealistic device/illustration polish
- Colour-correct the background image to match the app's brand palette
- Keep text sharp and legible — do not let enhancement blur or recolor it

### Step 4 — Post-process
Crop/resize to the exact required pixel dimensions per platform if the enhance step altered aspect ratio.

## Phase 7: Showcase

```bash
python showcase.py --screenshots screenshots/final/*.png --output screenshots/showcase.png
```

All final screenshots live in `screenshots/final/` — ready to upload.

## Font note (Windows)

`FONT_PATH` in `compose.py`, `sketch.py` (via import), and `span.py` (via import) all resolve from `compose.py`'s `FONT_PATH` constant. Default: `C:/Windows/Fonts/arialbd.ttf`. For SF Pro Display Black, download from Apple's developer site to `C:/Windows/Fonts/SF-Pro-Display-Black.otf` and update the constant in `compose.py`.
