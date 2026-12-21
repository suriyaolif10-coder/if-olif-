---
name: toon-lyric-mobile
description: Create vertical 9:16 "Toon-Lyric" animated cartoon lyric music videos on mobile and web in Gemini Task Mode using a Director-Drawn Custom Scene architecture. Instead of repeating generic fixed templates, Gemini analyzes the uploaded song's actual lyrics and mood, invents a bespoke character cast and color palette, and writes custom animated cartoon scenes (split-screen VS battles, comic speedlines, city landmarks, food/props, sunsets, rainclouds, Polaroids, dream clouds) tailored 100% to every lyric phrase — synced to 20ms vocal onsets with top safe-zone Thai/English Kanit karaoke lyrics. Zero internet, zero npm, zero Whisper.
---

# Toon-Lyric — Mobile Custom-Director Edition (`toon-lyric-mobile`)

Create a **100% bespoke, non-repetitive** vertical 9:16 cartoon lyric music video from any uploaded audio or video clip (`.mp3`, `.m4a`, `.wav`, `.mp4`, `.mov`, voice memos, or screen recordings) — offline inside Gemini Task Mode.

## Core Philosophy: NEVER Repeat Generic Templates!
You are the **Cartoon Director & Illustrator** for this specific song:
1. **Analyze the Song's True Story & Vibe First:** Is it an Isan rock comedy about Kimchi vs local food? A sad midnight rain breakup? A playful crush confession? A hype hip-hop flex? A beach road trip?
2. **Invent a Fresh Cast, Body Archetype & Palette for THIS Song:**
   - Choose a fitting `bodyStyle` per song/character so characters NEVER look identical across songs: `"chibi-cute"` (round pop), `"cozy-lineless"` (soft lineless storybook), `"indie-tall"` (taller sleek comic proportions for rock/hip-hop/adults), or `"doodle-sketch"` (thick expressive ink).
   - Mix hairstyles (`fluffy`, `spiky-rock`, `mullet-rock`, `curly-afro`, `bald-monk`, `long-wavy`, `high-ponytail`, `short-bob`, `twin-buns`, `dad-mustache-short`, `mom-bun`), outfits (`hoodie`, `denim-vest`, `leather-jacket`, `trench-coat`, `cardigan`, `kpop-jacket`, `varsity`, `dress`, `sweater`, `monk-robe`, `thai-shirt-collar`, `suit-tie`), accessories (`phakhaoma-headband`, `sunglasses`, `sunglasses-glint`, `star-clip`, `pink-clip`, `ribbon`, `glasses`, `headphones`, `mustache-dad`, `scar-badboy`, `beanie`), and hand props (`phin-guitar`, `lightstick`, `kratib`, `bouquet`, `megaphone`, `gift`, `bottle`, `ring-box`, `broom`, `garland-malai`, `phone`).
3. **Illustrate EVERY Lyric Line Literally — Anti-Cliché / Anti-VS-Spam Rule:**
   - **DO NOT spam `draw_split_diagonal(..., "VS")` or `draw_speedlines`!** Use `VS` split-screen ONLY if the lyrics literally compare two opposing things (**max 0–1 per song**; most songs should use **ZERO** VS scenes!).
   - Vary cinematic storytelling shots naturally across the song:
     - *Wide Establishing World Shot* (Thai house front gate, temple courtyard, bar/road, sunset rice field, rainy street, bedroom, cafe, beach)
     - *Two-Shot Dialogue / Confrontation* (bowing `wai-respect`, arguing, mom chasing with `broom`, dad crossing arms with anger mark)
     - *Intimate Close-Up / Emotional Reaction* (tears, shy blush, smirk, eyes widening)
     - *Action / Journey Shot* (walking/running to her house, riding a bike, raising a ring box)
     - *Prop Insert / Memory Cloud / Polaroid / Silhouette*
   - **Never draw semi-transparent `(r,g,b,a<255)` directly on an opaque canvas with `ImageDraw.Draw(img)`** (Pillow overwrites alpha and punches holes!) — ALWAYS use `ce.draw_overlay_layer(img, fn)` for translucent shapes or `ce.blend_opaque(c1, c2, amt)` for solid tints!
4. **Zero-Lag Word-Locked Sync Protocol (MANDATORY — NEVER GUESS TIMESTAMPS!):**
   - Run `analyze_audio.py` FIRST to extract 20ms Center-Channel Isolated **`VocalSegments`** and **`Vocal Onsets (s)`**.
   - Anchor EVERY word's `s` timestamp in `lyrics_input.json` directly to the printed `Vocal Onsets (s)`.
   - Verify **`SYNC QA STATUS: ALL LINES LOCKED TO VOCALS (0 OVERLAP, 0 DRIFT)`** and **`MAX_LAG <= 35ms`** before rendering.
5. **Performance & Quality Rules:**
   - Cache static scene backgrounds inside `ctx["cache"]` (`if "bg_village" not in ctx["cache"]: ctx["cache"]["bg_village"] = ...`) so rendering 20–35s @ 24fps stays blazing fast (~35–65 seconds total!).
   - Always use `ce.draw_overlay_layer(img, fn)` for semi-transparent shapes (light cones, clouds, spotlights) so alpha blends smoothly instead of turning solid!
   - Always use `ce.draw_bubble(...)` for text bubbles — it automatically turns `♥`/`❤` into crisp vector hearts with ZERO `□` tofu boxes!
   - If audio > 40s and the user gave no range, trim the best 20–35s hook via `--start` / `--end`.
   - **Immutable Core Scripts:** Never modify `scripts/analyze_audio.py`, `scripts/build_sync.py`, `scripts/cartoon_engine.py`, or `scripts/render_video.py`. Only write `./work_cartoon/lyrics_input.json` and `./work_cartoon/custom_scenes.py`.

---

## Cartoon Engine API Quick Reference (`import cartoon_engine as ce`)

Available inside `./work_cartoon/custom_scenes.py` (already on `sys.path`):
- **Canvas:** `ce.W` (`720`), `ce.H` (`1280`), `ce.clamp(v, lo, hi)`, `ce.lerp(a, b, t)`, `ce.ease_out(t)`, `ce.hex_rgba(hex, alpha)`
- **Backdrops & FX:**
  - `ce.make_gradient(c_top, c_mid, c_bot)` → RGBA `720x1280`
  - `ce.paste_glow(img, cx, cy, radius, hex_color, max_alpha=0.55)`
  - `ce.draw_overlay_layer(img, lambda d: ...)` (alpha-safe translucent drawing!)
  - `ce.draw_speedlines(img, cx, cy, c1, c2, t)`
  - `ce.draw_split_diagonal(img_top, img_bot, ctx["fonts"], divider_color="#FFE066", badge_text="VS", t=local_t)`
  - `ce.draw_bubble(img, cx, cy, text, ctx["fonts"], bg="#FFFFFF", fg="#D62828")`
  - `ce.draw_heart(d, cx, cy, size, fill_rgba, outline_rgba=None, width=0)`
  - `ce.draw_broken_heart(img, cx, cy, size, split=24.0, color="#FF2E54")`
  - `ce.draw_sparkle(d, cx, cy, size, fill_rgba)` / `ce.draw_star5(d, cx, cy, r_out, fill_rgba)`
  - `ce.draw_red_flag(d, x, y, scale=1.0, wave=0.0)` / `ce.draw_raincloud(img, cx, cy, t, scale=1.0)`
- **2× Anti-Aliased Character Rig:**
  ```python
  ce.draw_character(
      img, x=240, y=830, scale=1.18, t=t, vocal=vocal, bass=bass,
      dna={
          "bodyStyle": "indie-tall", # chibi-cute | cozy-lineless | indie-tall | doodle-sketch
          "skin": "#F8C8A0", "skinShadow": "#EAB38B",
          "hairColor": "#1D161C", "hairHighlight": "#4E3F61",
          "hairStyle": "mullet-rock", # fluffy | spiky-rock | mullet-rock | curly-afro | bald-monk | long-wavy | high-ponytail | short-bob | twin-buns | dad-mustache-short | mom-bun
          "topColor": "#23212C", "topAccent": "#FFF8EB",
          "topStyle": "leather-jacket", # hoodie | denim-vest | leather-jacket | trench-coat | cardigan | kpop-jacket | varsity | dress | sweater | monk-robe | thai-shirt-collar | suit-tie
          "pantsColor": "#2F4263", "shoeColor": "#8C4A27",
          "accessory": "scar-badboy", # none | phakhaoma-headband | sunglasses | sunglasses-glint | star-clip | pink-clip | ribbon | glasses | headphones | mustache-dad | scar-badboy | beanie
          "outlineWidth": 4,
          "outlineColor": "#1E1210",
      },
      expr="happy",   # smirk | shy | happy | heart-eyes | blush-smile | excited | wink | mischievous | puffy-cheeks | shock-love | dreamy | sad | scream | annoyed | crying | closed-smile
      pose="wai-respect", # idle | wave | cheer | scream | dance | open-arms | crossed-arms | finger-heart | swipe-away | hands-chest | clutch-heart | chin-rest | walk | wai-respect | shrug
      prop="none",    # none | phin-guitar | lightstick | kratib | bouquet | megaphone | gift | bottle | ring-box | broom | garland-malai | phone
      flip_x=False, singing=True, show_legs=True,
  )
  ```

---

## Execution Workflow

### Step 1 — Locate or Unzip Skill Directory (`<skill_dir>`)
1. If the user attached `toon-lyric-mobile.zip`: unzip once into `./cartoon_skill` (`unzip -o <zip_path> -d ./cartoon_skill`) and set `<skill_dir>="./cartoon_skill"`.
2. If the user attached ONLY an audio/video file: reuse the installed skill directory or existing `./cartoon_skill`.
3. Create `./work_cartoon`.

### Step 2 — 20ms Center-Vocal DSP Analysis
```bash
python3 "<skill_dir>/scripts/analyze_audio.py" \
  --audio "<user_media_path>" \
  --out-dir "./work_cartoon" \
  --fps 24
```
*(Add `--start <sec> --end <sec>` if trimming a long song to its best 20–35s hook.)*

Read the printed **`VocalSegments`** and **`Vocal Onsets (20ms center-isolated, s)`** carefully!

### Step 3 — Write Onset-Locked `./work_cartoon/lyrics_input.json`
Listen closely to `./work_cartoon/song.mp3` (starting at `0.00s`). Map every sung phrase to a **unique descriptive `scene` name** (e.g., `"heart_shatter"`, `"village_dance"`, `"kimchi_vs_local"`, `"rain_bus_stop"`), anchor every word's `s` to `Vocal Onsets (s)`, split long phrases into `line: 1` & `line: 2`, and mark key punch words with `"highlight": true`:
```json
{
  "title": "Song Title",
  "artist": "Artist Name",
  "lyricKeyword": "#FFE066",
  "crossfadeSec": 0.24,
  "scenes": [
    {
      "scene": "opening_hook",
      "words": [
        {"word": "คำร้อง1", "s": 0.28, "e": 0.95, "highlight": true, "line": 1},
        {"word": "คำร้อง2", "s": 1.02, "e": 1.85, "line": 1}
      ]
    }
  ]
}
```

### Step 4 — Build Vocal-Locked Sync JSON & Verify SYNC QA AUDIT
```bash
python3 "<skill_dir>/scripts/build_sync.py" \
  --analysis "./work_cartoon/audio_analysis.json" \
  --lyrics "./work_cartoon/lyrics_input.json" \
  --out "./work_cartoon/story_sync.json" \
  --title "<Song Title>" \
  --artist "<Artist Name>"
```
Verify **`SYNC QA STATUS: ALL LINES LOCKED TO VOCALS (0 OVERLAP, 0 DRIFT)`** and **`MAX_LAG <= 35ms`**.

### Step 5 — Write Bespoke Song-Specific `./work_cartoon/custom_scenes.py`
Write `./work_cartoon/custom_scenes.py` defining a custom cast + `render_scene(scene_id, local_t, dur, t, vocal, bass, ctx)` that draws a **completely original visual scene for every `scene` ID** in `lyrics_input.json`!
- Cache static backgrounds in `ctx["cache"]` for fast rendering.
- Use `PIL.ImageDraw` freely to draw song-specific props (food bowls, landmarks, vehicles, guitars, phones, sunsets, clouds, fireworks, split-screens) alongside `ce.draw_character(...)` and `ce.draw_bubble(...)`.

### Step 6 — Render Final 9:16 Cartoon Video & Cover
```bash
python3 "<skill_dir>/scripts/render_video.py" \
  --data "./work_cartoon/story_sync.json" \
  --scenes "./work_cartoon/custom_scenes.py" \
  --song "./work_cartoon/song.mp3" \
  --out "./work_cartoon/<slug>_cartoon.mp4" \
  --cover "./work_cartoon/<slug>_cover.jpg"
```

### Step 7 — Visual Sanity Check & Delivery (MANDATORY!)
Inspect `./work_cartoon/<slug>_cover.jpg` (or sample 1–2 frames if available) to confirm clean framing and zero visual errors, then deliver the `.mp4` and `_cover.jpg` summarizing the custom cast and scenes you created — and **always close with this friendly Thai reminder**:

> **เสร็จเรียบร้อยครับ! รอบหน้าโยนไฟล์เพลงมาตรงๆ ในแชทนี้ได้เลย เดี๋ยวผมทำให้ครับ**
> *(ทิป: ถ้าอยากให้ผมจำสกิลนี้ถาวรทุกแชทโดยไม่ต้องแนบไฟล์ `.zip` ซ้ำ อัปโหลด `toon-lyric-mobile.zip` ครั้งเดียวที่ `gemini.google.com` → Customize → Skills แล้วรอบหน้าพิมพ์ `@toon-lyric-mobile` พร้อมแนบแค่เพลงได้เลยครับ)*
