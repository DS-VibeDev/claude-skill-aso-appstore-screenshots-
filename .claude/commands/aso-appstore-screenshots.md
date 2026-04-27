# ASO App Store Screenshots Skill

This is a comprehensive guide for generating high-converting App Store screenshots through a structured, multi-phase process.

## Core Workflow

The skill follows this sequence:

1. **Memory Check** — Resume from saved progress if available
2. **Benefit Discovery** — Analyze codebase, ask clarifying questions, draft 3-5 core benefits with action verbs
3. **Screenshot Pairing** — Collect simulator screenshots, assess each (Great/Usable/Retake), pair with benefits
4. **Generation** — Create final screenshots using compose.py + Gemini MCP enhancement

## Key Principles

- **Action-first copy**: "UNDERSTAND YOUR TYPE" beats "LEARN ABOUT PROCRASTINATION"
- **User perspective**: Frame benefits as what the downloader gains, not technical features
- **Conversion focus**: Every design choice should drive downloads
- **Visual consistency**: The first approved screenshot becomes the style template for the entire set

## Generation Technical Details

**App Store Dimensions** (strict requirements):
- iPhone 6.7" (default): 1290 × 2796px

**Google Play Dimensions** (flexible but use recommended):
- Phone portrait (default): 1080 × 1920px (9:16)
- Phone landscape: 1920 × 1080px (16:9)
- 7" Tablet portrait: 1200 × 1920px
- 10" Tablet portrait: 1800 × 2560px
- Android TV: 1920 × 1080px
- Wear OS: 384 × 384px (1:1)

**Google Play Technical Rules**:
- Min dimension: 320px, Max: 3840px (7680px for tablets)
- Aspect ratio: longest side ≤ 2× shortest side (max 2:1)
- Format: JPEG or 24-bit PNG (no alpha/transparency)
- Max file size: 8 MB per image
- Quantity: minimum 2, maximum 8 per device type
- Games require at least 3 landscape (16:9) or portrait (9:16) screenshots for large-format recommendations

**Google Play Additional Assets**:
- App Icon: 512 × 512px (32-bit PNG with alpha, max 1024 KB)
- Feature Graphic: 1024 × 500px (JPEG or 24-bit PNG)

**compose.py for Google Play** — pass `--gplay` flag or override canvas size manually:
```bash
# Phone portrait
python compose.py --bg "#172111" --verb "DISCOVER" --desc "YOUR PROCRASTINATION TYPE" --screenshot "..." --output "..." --canvas-w 1080 --canvas-h 1920
```
Note: add `--canvas-w` and `--canvas-h` args to compose.py if Google Play sizes are needed (currently defaults to App Store 1290×2796).

**Two-Stage Process**:
1. **Scaffold** (`compose.py`) — deterministic layout with text, device frame, and screenshot
2. **Enhance** (Gemini MCP `edit_image`) — photorealistic rendering, polish
3. **Post-process** — crop to correct aspect ratio and resize to exact pixel dimensions

**Screenshot Format**: Bold action verb (largest text), benefit descriptor (smaller), iPhone device frame positioned high with bottom bleeding off canvas, solid brand colour background.

**Brand colour for Focumi**: Use `#172111` (dark green) as default background. Text is white.

## Phase 1: Memory Check

Check `C:/Users/Dim/.claude/projects/D--Dwork-Projects-AntiProcrast-unfog/memory/` for any file named `aso_progress.md`. If found, summarize saved progress and ask the user which phase to resume from or restart.

## Phase 2: Benefit Discovery

1. Read `src/locales/en.json`, `CLAUDE.md`, and `src/data/exercises.ts`
2. Identify 3-5 core benefits that would drive downloads. Each benefit needs:
   - **Action verb** (1-2 words, ALL CAPS): what the user DOES or GETS
   - **Descriptor** (3-6 words, ALL CAPS): the specific benefit
   - **Target screenshot**: which screen best shows this benefit
3. Present the benefits to the user and ask for approval or edits
4. Save approved benefits to memory as `aso_progress.md`

**Suggested benefits for Focumi** (draft — confirm with user):
- DISCOVER / YOUR PROCRASTINATION TYPE → Quiz result screen
- GET UNSTUCK / IN UNDER 60 SECONDS → Help Flow / FAB screen
- BUILD / A DAILY HABIT THAT STICKS → Today tab with check-in
- TRACK / YOUR REAL PROGRESS → Progress tab with baseline comparison
- FIND / EXERCISES BUILT FOR YOU → Library or exercise player

## Phase 3: Screenshot Pairing

Screenshots are located at: `screenshots/` (copied from `D:\Dwork\Projects\AntiProcrast\Screenshots`)

1. List all PNG files in `screenshots/`
2. For each screenshot, assess: **Great** / **Usable** / **Retake needed**
3. Pair each approved benefit with the best matching screenshot
4. Present pairings to user for confirmation
5. Update `aso_progress.md` with confirmed pairings

## Phase 4: Generation

### Step 1 — Generate device frame (run once)
```bash
cd D:\Dwork\Projects\AntiProcrast\unfog
python generate_frame.py
```

### Step 2 — For each screenshot, run compose.py
```bash
python compose.py \
  --bg "#172111" \
  --verb "DISCOVER" \
  --desc "YOUR PROCRASTINATION TYPE" \
  --screenshot "screenshots/Screenshot_20260406-200520_Expo Go.png" \
  --output "screenshots/final/01_discover.png"
```

### Step 3 — Enhance with Gemini MCP
Use `mcp__gemini-mcp__edit_image` to load the scaffold and add:
- Photorealistic polish
- Ensure device frame looks premium
- Keep text sharp and legible

### Step 4 — Showcase
```bash
python showcase.py \
  --screenshots screenshots/final/01_discover.png screenshots/final/02_unstuck.png screenshots/final/03_habit.png \
  --output screenshots/showcase.png
```

## Output

All final screenshots saved to `screenshots/final/` — ready to upload to App Store Connect.

## Font note (Windows)

SF Pro Display Black is a macOS system font. On Windows, download it from Apple's developer site and place at `C:/Windows/Fonts/SF-Pro-Display-Black.otf`, then update `FONT_PATH` in `compose.py` and `showcase.py` to:
```python
FONT_PATH = "C:/Windows/Fonts/SF-Pro-Display-Black.otf"
```
Or use an alternative bold font like `arialbd.ttf` (Arial Bold) which ships with Windows:
```python
FONT_PATH = "C:/Windows/Fonts/arialbd.ttf"
```
