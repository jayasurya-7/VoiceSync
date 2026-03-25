import os
import threading
from dubber.extractor import extract_audio
from dubber.transcriber import transcribe
from dubber.translator import translate
from dubber.tts import synthesize_timed
from dubber.merger import merge, get_video_duration_ms


def dub_video(video_path: str, lang: str, output_base: str,
              progress_callback, cancel_flag: threading.Event) -> str:
    """
    Full dubbing pipeline for one video + one language.

    Flow:
      1. Extract audio (WAV, 16kHz mono)
      2. Transcribe into timed segments [{text, start_ms, end_ms}, ...]
      3. Translate each segment individually (preserves per-segment timing)
      4. Generate a single dubbed audio track using timed TTS synthesis
         — each TTS clip is placed at the original start_ms with silence gaps
         — clips are speed-stretched to fit their original time slot
      5. Merge dubbed audio into video — output is padded/trimmed to exact
         original duration so video length never changes

    Returns output video path.
    """
    video_name = os.path.splitext(os.path.basename(video_path))[0]
    ext = os.path.splitext(video_path)[1]

    out_dir = os.path.join(output_base, video_name, lang)
    os.makedirs(out_dir, exist_ok=True)
    output_path = os.path.join(out_dir, f"{video_name}_{lang}{ext}")

    wav_path = None
    dubbed_wav_path = None

    try:
        # Step 1: Extract audio
        progress_callback({"type": "step", "step": "Extracting audio", "percent": 10})
        if cancel_flag.is_set():
            return
        wav_path = extract_audio(video_path)

        # Get exact video duration before any processing
        video_duration_ms = get_video_duration_ms(video_path)

        # Step 2: Transcribe → timed segments
        progress_callback({"type": "step", "step": "Transcribing speech", "percent": 25})
        if cancel_flag.is_set():
            return
        segments = transcribe(wav_path)
        if not segments:
            raise RuntimeError("Transcription returned no segments — video may have no speech.")

        # Step 3: Translate each segment individually
        progress_callback({"type": "step", "step": "Translating segments", "percent": 45})
        if cancel_flag.is_set():
            return
        for seg in segments:
            seg["translated_text"] = translate(seg["text"], lang)

        # Step 4: Timed TTS — generate one audio track matching original timing
        progress_callback({"type": "step", "step": "Generating dubbed audio", "percent": 65})
        if cancel_flag.is_set():
            return
        dubbed_wav_path = synthesize_timed(segments, lang, video_duration_ms)

        # Step 5: Merge — output duration is locked to original
        progress_callback({"type": "step", "step": "Merging audio into video", "percent": 88})
        if cancel_flag.is_set():
            return
        merge(video_path, dubbed_wav_path, output_path)

        progress_callback({"type": "step", "step": "Done", "percent": 100, "output": output_path})
        return output_path

    finally:
        if wav_path and os.path.exists(wav_path):
            os.unlink(wav_path)
        if dubbed_wav_path and os.path.exists(dubbed_wav_path):
            os.unlink(dubbed_wav_path)
