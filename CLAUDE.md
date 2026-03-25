# AI AutoDub App — Project Requirements

## Overview
A locally-running video dubbing/translation application. Users can dub single videos or entire folders of videos into multiple languages simultaneously. The dubbed output is saved in a separate folder.

## Tech Stack
- **Language:** Python 3.10+
- **UI:** Web UI (Flask or FastAPI backend + HTML/CSS/JS frontend), accessed via browser at `http://localhost:5000`
- **Video/Audio Processing:** FFmpeg (system dependency), moviepy
- **Speech-to-Text (Transcription):** `SpeechRecognition` library with Google Web Speech API (free, no billing required)
- **Translation:** `deep-translator` or `googletrans` library (free Google Translate, no API key required)
- **Text-to-Speech:** `gTTS` (Google Text-to-Speech, free)
- **Audio mixing:** `pydub`

## Core Features

### Input Selection
- Select a single video file via file picker
- Select an entire folder — all videos in the folder are queued for dubbing
- Supported input formats: `.mp4`, `.mkv`, `.avi`, `.mov`, `.webm`

### Language Selection
- Display a list of available target languages with checkboxes
- User can select multiple languages simultaneously
- Each video will be dubbed into all selected languages in one run

### Processing Pipeline (per video per language)
1. Extract audio from video using FFmpeg
2. Transcribe audio to text using SpeechRecognition + Google Web Speech API
3. Translate transcribed text using free Google Translate (googletrans/deep-translator)
4. Generate dubbed audio from translated text using gTTS
5. Replace original audio in video with dubbed audio using FFmpeg/moviepy
6. Save output video

### Output
- Output folder: `./dubbed_output/<video_name>/<language>/` relative to the input location
- Output filename: `<original_name>_<language_code>.<original_extension>`
- Output format: same as input format
- Original audio is replaced (not added as extra track)

### UI Features
- Progress bar per video and overall progress
- Status log (real-time updates in browser)
- Ability to set/change output folder path
- Start/Cancel dubbing button

## Project Structure
```
AI AutoDub APP/
├── app.py                  # Flask app entry point
├── dubber/
│   ├── __init__.py
│   ├── extractor.py        # Audio extraction via FFmpeg
│   ├── transcriber.py      # Speech-to-text via SpeechRecognition
│   ├── translator.py       # Translation via googletrans/deep-translator
│   ├── tts.py              # Text-to-speech via gTTS
│   ├── merger.py           # Audio/video merging via FFmpeg/moviepy
│   └── pipeline.py         # Orchestrates the full dubbing pipeline
├── static/
│   ├── css/style.css
│   └── js/app.js
├── templates/
│   └── index.html
├── requirements.txt
├── CLAUDE.md
└── dubbed_output/          # Auto-created at runtime
```

## Dependencies (requirements.txt)
```
flask
moviepy
SpeechRecognition
googletrans==4.0.0rc1
deep-translator
gTTS
pydub
```

## System Dependencies
- **FFmpeg** must be installed and available on PATH
- **Python 3.10+**

## Constraints & Notes
- All processing runs locally on the user's machine (Windows 11)
- No paid API keys required — uses free tiers only
- Google Web Speech API (used by SpeechRecognition) requires internet connection
- gTTS requires internet connection for TTS generation
- For very long videos, audio is split into chunks before transcription (Google Web Speech has a ~60s limit per request)
- Real-time progress is pushed to the browser via SSE (Server-Sent Events) or polling

## Known Limitations
- Google Web Speech free API is rate-limited and may fail on very long audio
- gTTS voice quality is robotic compared to neural TTS
- Translation quality depends on Google Translate accuracy
- Dubbed audio timing may not perfectly sync with video (no forced alignment)
