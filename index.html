import os
import yt_dlp
from flask import Flask, request, jsonify, send_file, render_template_string

app = Flask(__name__)

DOWNLOAD_FOLDER = "downloads"
os.makedirs(DOWNLOAD_FOLDER, exist_ok=True)

HTML_PAGE = """<!DOCTYPE html>
<html lang="id">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Universal Media Downloader</title>
  <style>
    body {
      font-family: system-ui, sans-serif;
      background-color: #121212;
      color: #ffffff;
      display: flex;
      justify-content: center;
      align-items: center;
      height: 100vh;
      margin: 0;
    }
    .container {
      background: #1e1e1e;
      padding: 2rem;
      border-radius: 12px;
      width: 100%;
      max-width: 420px;
      box-shadow: 0 8px 24px rgba(0,0,0,0.4);
      text-align: center;
    }
    input, select, button {
      width: 100%;
      padding: 12px;
      margin-top: 12px;
      border-radius: 8px;
      border: none;
      box-sizing: border-box;
      font-size: 1rem;
    }
    input, select {
      background: #2c2c2c;
      color: #fff;
    }
    button {
      background: #3b82f6;
      color: #fff;
      font-weight: bold;
      cursor: pointer;
    }
    button:hover {
      background: #2563eb;
    }
    #status {
      margin-top: 15px;
      font-size: 0.9rem;
      color: #a1a1aa;
    }
  </style>
</head>
<body>
  <div class="container">
    <h2>Media Downloader</h2>
    <input type="text" id="urlInput" placeholder="Tempel tautan video/foto di sini..." />
    <select id="typeSelect">
      <option value="video">Video (MP4)</option>
      <option value="audio">Audio (MP3)</option>
    </select>
    <button onclick="startDownload()">Unduh</button>
    <div id="status"></div>
  </div>

  <script>
    async function startDownload() {
      const url = document.getElementById("urlInput").value.trim();
      const type = document.getElementById("typeSelect").value;
      const status = document.getElementById("status");

      if (!url) {
        status.textContent = "Masukkan tautan terlebih dahulu.";
        return;
      }

      status.textContent = "Sedang memproses unduhan...";

      try {
        const response = await fetch("/download", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ url, type }),
        });

        if (!response.ok) {
          const err = await response.json();
          status.textContent = err.error || "Terjadi kesalahan.";
          return;
        }

        const blob = await response.blob();
        const downloadUrl = window.URL.createObjectURL(blob);
        const a = document.createElement("a");
        a.href = downloadUrl;
        a.download = type === "audio" ? "media.mp3" : "media.mp4";
        document.body.appendChild(a);
        a.click();
        a.remove();
        window.URL.revokeObjectURL(downloadUrl);

        status.textContent = "Unduhan selesai!";
      } catch (error) {
        status.textContent = "Gagal terhubung ke server lokal.";
      }
    }
  </script>
</body>
</html>
"""

@app.route("/", methods=["GET"])
def index():
    return render_template_string(HTML_PAGE)

@app.route("/download", methods=["POST"])
def download_media():
    data = request.get_json() or {}
    url = data.get("url")
    media_type = data.get("type", "video")

    if not url:
        return jsonify({"error": "URL tidak boleh kosong"}), 400

    ydl_opts = {
        "outtmpl": os.path.join(DOWNLOAD_FOLDER, "%(title)s.%(ext)s"),
        "noplaylist": True,
        "quiet": True,
    }

    if media_type == "audio":
        ydl_opts["format"] = "bestaudio/best"
        ydl_opts["postprocessors"] = [{
            "key": "FFmpegExtractAudio",
            "preferredcodec": "mp3",
            "preferredquality": "192",
        }]
    else:
        ydl_opts["format"] = "best[ext=mp4]/best"

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            filename = ydl.prepare_filename(info)
            if media_type == "audio":
                filename = os.path.splitext(filename)[0] + ".mp3"

        return send_file(filename, as_attachment=True)
    except Exception as e:
        return jsonify({"error": f"Gagal mengunduh media: {str(e)}"}), 500

if __name__ == "__main__":
    app.run(debug=True, port=5000)
