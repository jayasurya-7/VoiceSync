import subprocess


def get_video_duration_ms(video_path: str) -> int:
    """Return the duration of a video file in milliseconds using ffprobe."""
    cmd = [
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        video_path,
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"ffprobe failed: {result.stderr}")
    return int(float(result.stdout.strip()) * 1000)


def merge(video_path: str, audio_path: str, output_path: str) -> None:
    """
    Replace the audio stream of a video with dubbed audio using FFmpeg.

    - The dubbed audio track is padded with silence or trimmed so the
      output video duration exactly matches the original.
    - Video codec is copied unchanged (no re-encode).
    """
    video_dur_ms = get_video_duration_ms(video_path)
    video_dur_s = video_dur_ms / 1000.0

    # Build an audio filter that:
    #   1. apad  — appends silence if dubbed audio is shorter than video
    #   2. atrim — trims dubbed audio to exactly video duration if longer
    audio_filter = (
        f"[1:a]apad=whole_dur={video_dur_s},"
        f"atrim=end={video_dur_s},"
        f"asetpts=PTS-STARTPTS[a]"
    )

    cmd = [
        "ffmpeg", "-y",
        "-i", video_path,
        "-i", audio_path,
        "-filter_complex", audio_filter,
        "-map", "0:v:0",    # video from original
        "-map", "[a]",      # processed dubbed audio
        "-c:v", "copy",     # copy video stream, no re-encode
        "-shortest",
        output_path,
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"FFmpeg merge failed: {result.stderr}")
