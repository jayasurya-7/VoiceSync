# Change History

A record of every meaningful change made to the AI AutoDub App, why it was made, and what problem it solved.

---

## 2026-03-25 — Session 4: Anime / Cyberpunk UI redesign

### What changed
Complete visual overhaul of the UI into an anime/cyberpunk aesthetic.

### Files modified
- `templates/index.html` — restructured with new semantic sections, drop zone, step labels, badge header, card corner decorations
- `static/css/style.css` — full rewrite: CSS variables for neon colors, Orbitron/Rajdhani/Share Tech Mono fonts, glowing buttons, animated progress bar shimmer, scanline overlay, card entry animations, custom checkboxes, orb background divs, scrollbar styling
- `static/js/app.js` — updated file item markup to use new CSS classes, added drag-and-drop event wiring to drop zone
- `static/js/bg.js` — **new file**: animated canvas background with floating particles, connecting lines, and a subtle grid

### Design decisions
- Color palette: cyan (`#00f5ff`), pink (`#ff2d9b`), purple (`#9b30ff`) on near-black (`#04060f`) — classic anime/cyberpunk neon
- Fonts: Orbitron (headings/HUD labels), Rajdhani (body/buttons), Share Tech Mono (code/values)
- Scan lines CSS overlay gives a CRT/anime screen feel without hurting readability
- Animated floating orbs + particle canvas in `bg.js` create depth without hurting performance
- All animations use CSS transforms/opacity (GPU-accelerated, no layout thrash)

---

## 2026-03-25 — Session 3: Timing fix, duration fix, language accuracy, language search

### Problems reported
- Dubbed voice timing does not match the video (drifts out of sync)
- Output video length changes significantly compared to the original
- Language dubbing accuracy issues
- Requested a language search box with Indian languages listed first

### Root cause analysis

| Problem | Root Cause |
|---------|-----------|
| Timing drift | Old pipeline transcribed the whole video as one text blob, generated one long TTS clip. TTS speaks at a different rate, so sync drifts immediately. |
| Duration change | FFmpeg `-shortest` flag cut the output to whichever stream ended first. If TTS was shorter, video got truncated. If longer, the excess was silent. |
| Language inaccuracy | gTTS has different language codes than Google Translate for some languages (e.g. Odia = `ory` in gTTS, not `or`). No mapping existed. |

### Changes made

#### `dubber/transcriber.py` — complete rewrite
- **Before:** Returned a single string (whole-video transcript)
- **After:** Returns a list of timed segments: `[{text, start_ms, end_ms}, ...]`
- Uses `pydub.silence.split_on_silence` to find natural speech boundaries
- Merges small chunks, force-splits any chunk > 55s
- Each segment records its exact start/end time in the video

#### `dubber/tts.py` — new `synthesize_timed()` function added
- **Before:** Generated one MP3 for the entire translated text
- **After:** `synthesize_timed(segments, lang, video_duration_ms)` generates one WAV of exactly `video_duration_ms` length
- Each translated segment is synthesized separately and placed at its original `start_ms`
- If TTS clip is longer than the original slot: speed it up (up to 2x via `pydub.effects.speedup`)
- If TTS clip is shorter than the slot: pad with silence so the next word starts at the right time
- Clip is overlaid onto a silent canvas of exact video length
- Added `GTTS_CODE_MAP` to translate language codes that differ between Google Translate and gTTS (e.g. `or` → `ory` for Odia)

#### `dubber/merger.py` — duration locking added
- **Before:** Used `-shortest` flag which could truncate or mismatch video length
- **After:** Added `get_video_duration_ms()` (using ffprobe) and applied FFmpeg filter `apad + atrim` to lock audio to exact video duration
- Output video is guaranteed to have the same duration as the input

#### `dubber/pipeline.py` — updated flow
- **Before:** `transcribe() → translate(whole_text) → synthesize(whole_text) → merge()`
- **After:** `transcribe() → translate_each_segment() → synthesize_timed(segments) → merge()`
- Gets video duration before processing (used to lock output length)
- Passes `translated_text` per segment into `synthesize_timed`

#### `static/js/app.js` — language list updated
- Indian languages moved to the top of the list (Hindi, Tamil, Telugu, Kannada, Malayalam, Marathi, Gujarati, Punjabi, Bengali, Odia, Assamese, Urdu, Nepali, Sinhala)
- Languages grouped under "Indian Languages" and "International Languages" headers
- Added real-time search box filtering by name or language code

### What we learned
- Dubbing sync requires **segment-level TTS placement**, not whole-text TTS. The translated text will always be a different length than the original speech — the fix is to work segment-by-segment and use speed adjustment + silence padding.
- Video duration must be **explicitly locked** using `apad`+`atrim` in FFmpeg — never rely on `-shortest` for dubbing.
- gTTS language codes do not always match Google Translate codes. A mapping table is required.

---

## 2026-03-25 — Session 2: Language search + Indian languages

### Problems reported
- Language list did not include most Indian languages
- No way to search/filter languages quickly

### Changes made

#### `static/js/app.js`
- Added 14 Indian languages (Hindi, Tamil, Telugu, Kannada, Malayalam, Marathi, Gujarati, Punjabi, Bengali, Odia, Assamese, Urdu, Nepali, Sinhala)
- Added `group` field per language ("Indian" / "International")
- `buildLangGrid(filter)` now filters by name/code, renders group headers

#### `templates/index.html`
- Added `<input id="lang-search">` search field above the language grid

#### `static/css/style.css`
- Added styles for `.lang-search-wrap`, `.lang-group-header`, `.lang-row`, `.no-results`

---

## 2026-03-25 — Session 1: Initial project build

### What was built
Full application from scratch based on requirements gathering.

### Stack chosen
- Python + Flask web server
- SpeechRecognition + Google Web Speech API (free, no billing)
- deep-translator (Google Translate, free)
- gTTS (Google Text-to-Speech, free)
- FFmpeg for audio/video processing

### Files created
| File | Purpose |
|------|---------|
| `app.py` | Flask server with upload, start, SSE progress, cancel routes |
| `requirements.txt` | Python dependencies |
| `dubber/__init__.py` | Package init |
| `dubber/extractor.py` | FFmpeg audio extraction |
| `dubber/transcriber.py` | SpeechRecognition chunked transcription |
| `dubber/translator.py` | deep-translator wrapper |
| `dubber/tts.py` | gTTS wrapper |
| `dubber/merger.py` | FFmpeg video+audio merge |
| `dubber/pipeline.py` | Pipeline orchestration |
| `templates/index.html` | Single-page web UI |
| `static/css/style.css` | Dark theme |
| `static/js/app.js` | Frontend logic (file picker, language grid, SSE) |
| `CLAUDE.md` | Project requirements documentation |
