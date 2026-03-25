import os
import tempfile
from gtts import gTTS
from pydub import AudioSegment

# gTTS uses different codes from Google Translate for some languages
GTTS_CODE_MAP = {
    "zh-CN": "zh-CN",
    "zh-TW": "zh-TW",
    "or":    "ory",      # Odia
    "as":    "as",       # Assamese (not supported by gTTS — falls back to Hindi)
    "pa":    "pa",       # Punjabi (Gurmukhi)
}

# Languages gTTS does not support — fall back to English TTS as placeholder
GTTS_UNSUPPORTED = {"as", "ory"}


def _gtts_lang(lang_code: str) -> str:
    return GTTS_CODE_MAP.get(lang_code, lang_code)


def synthesize(text: str, lang_code: str) -> str:
    """
    Generate speech audio from text using gTTS.
    Returns path to a temporary MP3 file.
    """
    if not text.strip():
        raise ValueError("Cannot synthesize empty text")
    gtts_lang = _gtts_lang(lang_code)
    if gtts_lang in GTTS_UNSUPPORTED:
        gtts_lang = "hi"  # closest supported fallback for Assamese/Odia
    tts = gTTS(text=text, lang=gtts_lang, slow=False)
    tmp = tempfile.NamedTemporaryFile(suffix=".mp3", delete=False)
    tmp.close()
    tts.save(tmp.name)
    return tmp.name


def synthesize_timed(segments: list[dict], lang_code: str, video_duration_ms: int) -> str:
    """
    Generate a single dubbed audio track that respects the original timing.

    For each segment:
      1. Generate TTS for the translated text.
      2. Time-stretch it (via pydub speedup) to fit the original segment duration.
      3. Place it at the original start_ms with silence padding.

    Returns path to a WAV file of exactly video_duration_ms length.
    """
    from pydub.effects import speedup

    output = AudioSegment.silent(duration=video_duration_ms)

    for seg in segments:
        text = seg.get("translated_text") or seg.get("text", "")
        if not text.strip():
            continue

        start_ms = seg["start_ms"]
        end_ms = min(seg["end_ms"], video_duration_ms)
        slot_ms = end_ms - start_ms
        if slot_ms <= 0:
            continue

        # Generate TTS
        mp3_tmp = None
        try:
            mp3_tmp = synthesize(text, lang_code)
            tts_audio = AudioSegment.from_mp3(mp3_tmp)
        finally:
            if mp3_tmp and os.path.exists(mp3_tmp):
                os.unlink(mp3_tmp)

        tts_ms = len(tts_audio)
        if tts_ms == 0:
            continue

        # Stretch or compress TTS to fit the slot
        ratio = tts_ms / slot_ms
        if ratio > 1.05:
            # TTS is longer than slot — speed up (max 2.0x, then truncate)
            speed = min(ratio, 2.0)
            tts_audio = speedup(tts_audio, playback_speed=speed)
        elif ratio < 0.7:
            # TTS is much shorter than slot — pad with silence at the end
            padding = AudioSegment.silent(duration=int(slot_ms - tts_ms))
            tts_audio = tts_audio + padding

        # Trim to slot if still slightly over
        tts_audio = tts_audio[:slot_ms]

        # Overlay at the correct position
        output = output.overlay(tts_audio, position=start_ms)

    # Export as WAV
    out_tmp = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
    out_tmp.close()
    output.export(out_tmp.name, format="wav")
    return out_tmp.name
