import os
import json
import queue
import threading
import tempfile
from werkzeug.utils import secure_filename
from flask import Flask, render_template, request, Response, jsonify
from dubber.pipeline import dub_video

app = Flask(__name__)

UPLOAD_FOLDER = os.path.join(tempfile.gettempdir(), "autodub_uploads")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Global state
_progress_queue = queue.Queue()
_cancel_flag = threading.Event()
_processing_thread = None


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/upload", methods=["POST"])
def upload():
    """Receive uploaded video files, save to temp dir, return their paths."""
    files = request.files.getlist("videos")
    if not files:
        return jsonify({"error": "No files received"}), 400
    paths = []
    for f in files:
        filename = secure_filename(f.filename)
        dest = os.path.join(UPLOAD_FOLDER, filename)
        f.save(dest)
        paths.append(dest)
    return jsonify({"paths": paths})


@app.route("/api/start", methods=["POST"])
def start():
    global _processing_thread, _cancel_flag

    data = request.get_json()
    videos = data.get("videos", [])
    languages = data.get("languages", [])
    output_dir = data.get("output_dir", "dubbed_output")

    if not videos or not languages:
        return jsonify({"error": "No videos or languages selected"}), 400

    if _processing_thread and _processing_thread.is_alive():
        return jsonify({"error": "Already processing"}), 409

    # Clear old state
    _cancel_flag.clear()
    with _progress_queue.mutex:
        _progress_queue.queue.clear()

    def run():
        total = len(videos) * len(languages)
        done = 0
        for video_path in videos:
            for lang in languages:
                if _cancel_flag.is_set():
                    _progress_queue.put({"type": "cancelled"})
                    return
                def cb(event, video=video_path, language=lang):
                    _progress_queue.put({**event, "video": os.path.basename(video), "language": language})
                try:
                    dub_video(video_path, lang, output_dir, cb, _cancel_flag)
                except Exception as e:
                    _progress_queue.put({
                        "type": "error",
                        "video": os.path.basename(video_path),
                        "language": lang,
                        "message": str(e)
                    })
                done += 1
                _progress_queue.put({
                    "type": "overall",
                    "percent": int(done / total * 100)
                })
        _progress_queue.put({"type": "done"})

    _processing_thread = threading.Thread(target=run, daemon=True)
    _processing_thread.start()
    return jsonify({"status": "started"})


@app.route("/api/progress")
def progress():
    def event_stream():
        while True:
            try:
                event = _progress_queue.get(timeout=30)
                yield f"data: {json.dumps(event)}\n\n"
                if event.get("type") in ("done", "cancelled"):
                    break
            except queue.Empty:
                yield "data: {\"type\": \"ping\"}\n\n"

    return Response(event_stream(), mimetype="text/event-stream",
                    headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})


@app.route("/api/cancel", methods=["POST"])
def cancel():
    _cancel_flag.set()
    return jsonify({"status": "cancelling"})


if __name__ == "__main__":
    app.run(debug=True, port=5000, threaded=True)
