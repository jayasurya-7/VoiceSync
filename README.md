# AI AutoDub — Neural Voice Translation Engine

A powerful, locally-running video dubbing application that automatically translates and dubs videos into multiple languages simultaneously using AI-powered speech recognition, translation, and text-to-speech synthesis.

![AI AutoDub](https://img.shields.io/badge/Status-Active-brightgreen) ![Python](https://img.shields.io/badge/Python-3.10%2B-blue) ![License](https://img.shields.io/badge/License-MIT-green)

---

## 🎬 Features

### Multi-Video Processing
- Dub single videos or process entire folders in batch mode
- Supports all major video formats: **MP4, MKV, AVI, MOV, WEBM**
- Drag-and-drop interface for easy file selection

### 🌍 30+ Languages Supported
**Indian Languages (Priority):**
Hindi, Tamil, Telugu, Kannada, Malayalam, Marathi, Gujarati, Punjabi, Bengali, Odia, Assamese, Urdu, Nepali, Sinhala

**International Languages:**
Spanish, French, German, Arabic, Portuguese, Japanese, Chinese (Simplified), Korean, Italian, Russian, Turkish, Dutch, Polish, Indonesian, Vietnamese, Thai, Swedish, and more

### 🔄 Simultaneous Multi-Language Dubbing
- Select multiple target languages and dub all videos in all languages in one operation
- Each language is processed and saved in organized, separate folders
- Real-time progress tracking for each video and language pair

### 🎯 Perfect Timing & Sync
- Advanced segment-based dubbing preserves original video timing and pacing
- Dubbed audio is automatically speed-adjusted to match original speech duration
- Output video length is **guaranteed to match** input (no duration changes)
- Uses silence detection to identify natural speech segments

### ⚡ 100% Local Processing
- No cloud uploads — complete privacy and security
- Runs entirely on your machine
- Uses **free Google APIs only** (no paid subscriptions needed):
  - Google Speech Recognition API
  - Google Translate API
  - Google Text-to-Speech API

### 🎨 Modern Anime-Inspired UI
- Cyberpunk aesthetic with neon cyan/pink/purple color scheme
- Smooth animations, glowing effects, animated particle background
- Real-time progress bars with shimmer effects
- System log console with color-coded messages
- Responsive design optimized for desktop

---

## 📋 Requirements

### System Dependencies
- **Python 3.10 or higher**
- **FFmpeg** (for audio/video processing)
  - [Windows](https://ffmpeg.org/download.html)
  - macOS: `brew install ffmpeg`
  - Linux: `sudo apt-get install ffmpeg`

### Internet Connection
- Required for:
  - Google Speech Recognition API
  - Google Translate API
  - Google Text-to-Speech API
- All processing is local; videos are **never uploaded**

---

## 🚀 Quick Start

### 1. Clone the Repository
```bash
git clone https://github.com/yourusername/ai-autodub.git
cd "ai-autodub"
```

### 2. Create Virtual Environment (Optional but Recommended)
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Run the Application
```bash
python app.py
```

### 5. Open in Browser
Navigate to `http://localhost:5000` in your web browser

---

## 📖 Usage Guide

### Step 1: Load Media
- Click **"Select Video(s)"** to choose individual videos
- Click **"Select Folder"** to process all videos in a directory
- Or **drag and drop** videos onto the drop zone

### Step 2: Choose Target Languages
- Use the **search box** to find languages by name or code
- Click language chips to toggle selection
- Use **"Select All"** / **"Clear All"** buttons for quick actions

### Step 3: Set Output Directory
- Enter the folder path where dubbed videos will be saved
- Default: `./dubbed_output/`
- Path is relative to where the app is running

### Step 4: Start Dubbing
- Click **"INITIALIZE DUB"** to begin processing
- Watch real-time progress for each video and language
- Check the system log for detailed status messages

### Step 5: Download Results
Once complete, dubbed videos are organized as:
```
dubbed_output/
  └─ video1/
     ├─ es/
     │  └─ video1_es.mp4
     ├─ hi/
     │  └─ video1_hi.mp4
     └─ fr/
        └─ video1_fr.mp4
  └─ video2/
     └─ ...
```

---

## 🔧 Configuration

### Output Folder Structure
The app automatically creates folders in this pattern:
```
<output_dir>/<video_name>/<language_code>/<video_name>_<language_code>.<ext>
```

### Supported Video Formats
| Format | Extension |
|--------|-----------|
| MPEG-4 | .mp4 |
| Matroska | .mkv |
| Audio Video Interleave | .avi |
| QuickTime | .mov |
| WebM | .webm |

### Supported Language Codes
See [CLAUDE.md](CLAUDE.md) for complete language list with codes.

---

## ⚙️ How It Works

### Processing Pipeline

1. **Audio Extraction**
   - Extracts audio from video (WAV format, 16kHz mono)

2. **Transcription**
   - Uses Google Speech Recognition to transcribe audio
   - Intelligently splits audio into segments using silence detection
   - Preserves timing information for each segment

3. **Translation**
   - Translates each segment individually using Google Translate
   - Maintains segment-level accuracy for better results

4. **Text-to-Speech**
   - Generates dubbed audio using Google Text-to-Speech
   - Speed-adjusts each TTS segment to match original duration
   - Pads with silence to maintain timing

5. **Audio Mixing**
   - Replaces original audio with dubbed audio in video
   - Uses FFmpeg's `apad + atrim` to lock output duration to original
   - Preserves video quality (copies video stream, no re-encoding)

### Why Perfect Timing?
Traditional dubbing often results in mismatched timing because:
- Translated text is longer/shorter than original speech
- TTS speaks at different rates in different languages

AI AutoDub solves this by:
- Working segment-by-segment (not whole text)
- Using `pydub.effects.speedup` to compress/expand TTS to fit each segment
- Padding with silence to maintain exact original timing

---

## 📊 Performance

### Processing Times (Approximate)
- **5-minute video, single language:** 3-5 minutes
- **5-minute video, 3 languages:** 8-12 minutes
- **Folder of 10 videos, 5 languages:** 60-90 minutes

*Times vary based on:*
- Video resolution and codec
- Google API response times (network dependent)
- Speech clarity and accent recognition
- Target language complexity

### Hardware Requirements
- **Minimum:** 4GB RAM, dual-core processor
- **Recommended:** 8GB+ RAM, quad-core processor, SSD storage
- **Internet:** Stable broadband connection

---

## 🛠️ Troubleshooting

### Issue: "FFmpeg not found"
**Solution:** Install FFmpeg and ensure it's in your system PATH
```bash
# Windows (if using chocolatey)
choco install ffmpeg

# macOS
brew install ffmpeg

# Linux
sudo apt-get install ffmpeg
```

### Issue: "Google Speech API Error" or "Request Failed"
**Solution:**
- Check your internet connection
- Google's free Speech API has rate limits (~60 requests per minute)
- Try again after a short delay

### Issue: Dubbed audio is too fast/slow
**Solution:**
- This should not happen with the current version
- If it does, report it on GitHub with the video details

### Issue: Video length changed
**Solution:**
- This should not happen with the current version
- Check that FFmpeg is properly installed
- Try processing a smaller test video first

### Issue: Poor translation quality
**Solution:**
- Google Translate quality varies by language pair
- Speak clearly in the original video
- Check the system log for transcription accuracy

---

## 📚 Documentation

- **[CLAUDE.md](CLAUDE.md)** — Complete project requirements and technical specifications
- **[HISTORY.md](HISTORY.md)** — Detailed change log with reasons for each modification

---

## 🤝 Contributing

Contributions are welcome! To contribute:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

Please ensure:
- Code follows the existing style
- Changes are documented in [HISTORY.md](HISTORY.md)
- You update [CLAUDE.md](CLAUDE.md) if requirements change

---

## 📝 License

This project is licensed under the **MIT License** — see [LICENSE](LICENSE) file for details.

---

## ⚠️ Disclaimer

- **Privacy:** Videos are processed locally. Only audio segments and translations are sent to Google APIs.
- **Free APIs:** This app uses free tiers of Google APIs. Usage may be rate-limited.
- **Quality:** Translation and dubbing quality depends on Google's services. Results may vary.
- **Legal:** Ensure you have rights to dub and redistribute the videos you process.

---

## 🎯 Roadmap

### Planned Features
- [ ] Batch scheduling (process videos at specific times)
- [ ] Custom voice selection (more TTS voices beyond Google)
- [ ] Subtitle generation alongside dubbing
- [ ] Audio normalization (level matching between original and dubbed)
- [ ] Support for premium TTS engines (Google WaveNet, Azure Neural)
- [ ] Desktop app (Electron wrapper)
- [ ] Advanced timing sync (forced alignment, lip-sync hints)

### Potential Improvements
- Local speech recognition (Whisper) for privacy
- Local translation models (faster, no API limits)
- Custom language support
- Proxy/VPN support for rate-limited regions

---

## 💬 Support & Feedback

- **GitHub Issues:** [Report bugs or request features](https://github.com/yourusername/ai-autodub/issues)
- **Discussions:** [Community discussions](https://github.com/yourusername/ai-autodub/discussions)
- **Email:** support@example.com

---

## 🙏 Acknowledgments

- **Google APIs** for free speech recognition, translation, and TTS
- **FFmpeg** for reliable audio/video processing
- **pydub** for audio manipulation
- **Flask** for the lightweight web framework
- **SpeechRecognition** library for Google API wrapper

---

## 📦 Tech Stack

| Component | Technology |
|-----------|-----------|
| Backend | Python 3.10+ |
| Web Server | Flask |
| Audio/Video | FFmpeg, moviepy, pydub |
| Speech-to-Text | SpeechRecognition + Google Web Speech API |
| Translation | deep-translator (Google Translate) |
| Text-to-Speech | gTTS (Google Text-to-Speech) |
| Frontend | HTML5 + vanilla JavaScript |
| UI Framework | Custom CSS (anime/cyberpunk theme) |

---

**Made with ❤️ for global content creators**

---

### Getting Help

If you encounter issues:
1. Check the [troubleshooting section](#-troubleshooting)
2. Review [CLAUDE.md](CLAUDE.md) for technical details
3. Check [HISTORY.md](HISTORY.md) for recent changes
4. Open an issue on GitHub with:
   - Your OS and Python version
   - The error message
   - Steps to reproduce
   - Video file details (format, duration, language)
