import os
import math
import tempfile
import speech_recognition as sr
from pydub import AudioSegment, silence

# Each chunk ≤ 55s to stay under Google Web Speech 60s limit
CHUNK_DURATION_MS = 55_000


def transcribe(wav_path: str) -> list[dict]:
    """
    Transcribe a WAV file using Google Web Speech API.
    Splits on silence boundaries to keep chunks under 55s.
    Returns a list of segments: [{"text": str, "start_ms": int, "end_ms": int}, ...]
    """
    audio = AudioSegment.from_wav(wav_path)
    total_ms = len(audio)

    # Detect silence-based chunks (min 500ms silence, -40 dBFS threshold)
    raw_chunks = silence.split_on_silence(
        audio,
        min_silence_len=500,
        silence_thresh=-40,
        keep_silence=300,
    )

    # If no silence found (or very short audio), fall back to fixed-size chunks
    if not raw_chunks:
        raw_chunks = [audio]

    # Merge tiny chunks and split oversized ones so each is ≤ CHUNK_DURATION_MS
    chunks = []       # list of (AudioSegment, start_ms)
    cursor_ms = 0
    carry = None
    carry_start = 0

    for chunk in raw_chunks:
        chunk_len = len(chunk)
        if carry is None:
            carry = chunk
            carry_start = cursor_ms
        else:
            if len(carry) + chunk_len <= CHUNK_DURATION_MS:
                carry = carry + chunk  # merge
            else:
                chunks.append((carry, carry_start))
                carry = chunk
                carry_start = cursor_ms
        cursor_ms += chunk_len

    if carry is not None and len(carry) > 0:
        chunks.append((carry, carry_start))

    # Split any chunk still > CHUNK_DURATION_MS by force
    final_chunks = []
    for seg, start in chunks:
        if len(seg) <= CHUNK_DURATION_MS:
            final_chunks.append((seg, start))
        else:
            sub_start = 0
            while sub_start < len(seg):
                sub_end = min(sub_start + CHUNK_DURATION_MS, len(seg))
                final_chunks.append((seg[sub_start:sub_end], start + sub_start))
                sub_start = sub_end

    recognizer = sr.Recognizer()
    segments = []

    for seg, start_ms in final_chunks:
        end_ms = start_ms + len(seg)
        tmp = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
        tmp.close()
        seg.export(tmp.name, format="wav")
        try:
            with sr.AudioFile(tmp.name) as source:
                audio_data = recognizer.record(source)
            text = recognizer.recognize_google(audio_data)
            if text.strip():
                segments.append({"text": text, "start_ms": start_ms, "end_ms": end_ms})
        except sr.UnknownValueError:
            pass  # silent / inaudible segment
        except sr.RequestError as e:
            raise RuntimeError(f"Google Speech API error: {e}")
        finally:
            os.unlink(tmp.name)

    return segments
