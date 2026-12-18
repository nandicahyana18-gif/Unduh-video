"""vidpull - web sederhana untuk mengunduh video dari link, ditenagai yt-dlp."""
import ipaddress
import os
import re
import shutil
import socket
import tempfile
import time
from collections import defaultdict, deque
from urllib.parse import urlparse

import yt_dlp
from flask import Flask, jsonify, request, send_file
from werkzeug.middleware.proxy_fix import ProxyFix

app = Flask(__name__)
app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1)  # IP asli di belakang proxy Render

COOKIES_FILE = os.environ.get("COOKIES_FILE")            # opsional, untuk konten berbatas umur / login
MAX_DURATION = int(os.environ.get("MAX_DURATION", 3600))  # detik
RATE_LIMIT = int(os.environ.get("RATE_LIMIT", 10))        # request per menit per IP
# Alamat frontend yang boleh memanggil API, pisahkan dengan koma. Contoh: https://vidpull.pages.dev
ALLOWED_ORIGINS = [o.strip() for o in os.environ.get("ALLOWED_ORIGIN", "*").split(",") if o.strip()]

_hits = defaultdict(deque)


@app.after_request
def add_cors(resp):
    origin = request.headers.get("Origin", "")
    if "*" in ALLOWED_ORIGINS:
        resp.headers["Access-Control-Allow-Origin"] = "*"
    elif origin in ALLOWED_ORIGINS:
        resp.headers["Access-Control-Allow-Origin"] = origin
        resp.headers["Vary"] = "Origin"
    resp.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
    resp.headers["Access-Control-Allow-Headers"] = "Content-Type"
    resp.headers["Access-Control-Expose-Headers"] = "Content-Disposition"
    return resp


@app.before_request
def rate_limit():
    if not request.path.startswith("/api/") or request.path == "/api/health" or request.method == "OPTIONS":
        return None
    now = time.time()
    q = _hits[request.remote_addr]
    while q and now - q[0] > 60:
        q.popleft()
    if len(q) >= RATE_LIMIT:
        return jsonify(error="Terlalu banyak permintaan. Coba lagi sebentar."), 429
    q.append(now)
    return None


def validate_url(url):
    """Tolak URL non-http(s) dan alamat jaringan internal (SSRF)."""
    if not url:
        return "Tempel link video dulu."
    p = urlparse(url)
    if p.scheme not in ("http", "https") or not p.hostname:
        return "Link harus diawali http:// atau https://"
    try:
        for res in socket.getaddrinfo(p.hostname, None):
            if not ipaddress.ip_address(res[4][0]).is_global:
                return "Alamat ini tidak diizinkan."
    except (socket.gaierror, ValueError):
        return "Alamat tidak bisa ditemukan."
    return None


def base_opts():
    opts = {
        "quiet": True,
        "no_warnings": True,
        "noplaylist": True,
        "socket_timeout": 15,
    }
    if COOKIES_FILE and os.path.exists(COOKIES_FILE):
        opts["cookiefile"] = COOKIES_FILE
    return opts


def clean_error(e):
    msg = re.sub(r"\x1b\[[0-9;]*m", "", str(e))
    return msg.replace("ERROR: ", "")[:300]


@app.get("/")
def root():
    return jsonify(service="vidpull", status="ok")


@app.get("/api/health")
def health():
    return jsonify(status="ok")


@app.post("/api/info")
def info():
    url = (request.get_json(silent=True) or {}).get("url", "").strip()
    err = validate_url(url)
    if err:
        return jsonify(error=err), 400
    try:
        with yt_dlp.YoutubeDL(base_opts()) as ydl:
            data = ydl.extract_info(url, download=False)
    except yt_dlp.utils.DownloadError as e:
        return jsonify(error=clean_error(e)), 422
    if data.get("entries"):
        data = next(iter(data["entries"]), None) or {}
    heights = sorted(
        {f["height"] for f in data.get("formats", []) if f.get("height") and f.get("vcodec") != "none"},
        reverse=True,
    )
    return jsonify(
        title=data.get("title") or "video",
        thumbnail=data.get("thumbnail"),
        duration=data.get("duration"),
        uploader=data.get("uploader"),
        heights=heights,
    )


@app.get("/api/download")
def download():
    url = request.args.get("url", "").strip()
    mode = request.args.get("mode", "video")
    err = validate_url(url)
    if err:
        return jsonify(error=err), 400

    tmp = tempfile.mkdtemp(prefix="vidpull_")
    opts = base_opts()
    opts["outtmpl"] = os.path.join(tmp, "%(title).80B.%(ext)s")
    opts["match_filter"] = yt_dlp.utils.match_filter_func(f"duration <=? {MAX_DURATION}")

    if mode == "audio":
        opts["format"] = "bestaudio/best"
        opts["postprocessors"] = [
            {"key": "FFmpegExtractAudio", "preferredcodec": "mp3", "preferredquality": "192"}
        ]
    else:
        try:
            h = int(request.args.get("height", 0))
        except ValueError:
            h = 0
        cap = f"[height<={h}]" if h > 0 else ""
        opts["format"] = f"bv*{cap}+ba/b{cap}/b"
        opts["merge_output_format"] = "mp4"

    try:
        with yt_dlp.YoutubeDL(opts) as ydl:
            ydl.download([url])
        files = os.listdir(tmp)
        if not files:
            raise yt_dlp.utils.DownloadError(
                f"Video dilewati (mungkin lebih panjang dari {MAX_DURATION // 60} menit)."
            )
        path = os.path.join(tmp, files[0])
        resp = send_file(path, as_attachment=True, download_name=files[0])
    except yt_dlp.utils.DownloadError as e:
        shutil.rmtree(tmp, ignore_errors=True)
        return jsonify(error=clean_error(e)), 422

    resp.call_on_close(lambda: shutil.rmtree(tmp, ignore_errors=True))
    return resp


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 8000)))
