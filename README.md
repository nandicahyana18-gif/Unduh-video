# Unduh-video
Untuk unduh
Pratinjau

Kode

Salahkan
65 baris (50 lokasi) · 3,05 KB
vidpull
Web untuk mengunduh video dari link, ditenagai yt-dlp (YouTube, TikTok, Instagram, X, Facebook, Reddit, dan banyak situs lain, termasuk situs dewasa).

Arsitektur gratis, semuanya terhubung ke satu repo GitHub:

GitHub (kode)
 ├── web/      → Cloudflare Pages  (tampilan, statis)
 └── backend/  → Render free       (Flask + yt-dlp + ffmpeg)
Cloudflare Pages hanya bisa file statistic, jadi proses unduh berjalan di Render.

Sebarkan
1. Unggah ke GitHub
git init && git add . && git commit -m "vidpull"
git branch -M main
git remote add origin https://github.com/USERNAME/vidpull.git
git push -u origin main
2. Backend di Render
Daftar di render.com , lalu New → Blueprint dan pilih repo ini. File render.yamlsudah mengatur semuanya (Docker, plan free).
Setelah jadi, catat alamatnya, misalnya https://vidpull-api.onrender.com.
3. Frontend di Cloudflare Pages
Edit web/config.js, isi API_BASEdengan alamat Render tadi, lalu commit dan push.
Di Cloudflare: Pekerja & Halaman → Buat → Halaman → Hubungkan ke Git , pilih repo ini.
Pengaturan build:
Pengaturan kerangka kerja: Tidak ada
Perintah build: (kosongkan)
Direktori keluaran build:web
Setelah terbit (misalnya https://vidpull.pages.dev), ubah ALLOWED_ORIGINdi Render (Environment) ke alamat itu supaya hanya situs Anda yang bisa memakai API.
Setiap git pushakan otomatis memperbarui keduanya.

Jalankan lokal
cd backend
pip install -r requirements.txt     # butuh ffmpeg terpasang
python app.py                        # API di http://localhost:8000
Lalu ubah web/config.jske http://localhost:8000dan buka web/index.html.

Konten 18+ / berbatas umur
Situs dewasa yang didukung yt-dlp bisa dipakai langsung lewat link.
Video berbatas umur di platform seperti YouTube atau X butuh login. Ekspor cookies dari akun Anda sendiri , lalu di Render tambahkan Secret File bernama cookies.txtdan env COOKIES_FILE=/etc/secrets/cookies.txt. Jangan komit file cookie ke GitHub.
Batasan paket gratis
Server tidur setelah 15 menit sepi dan butuh sekitar 1 menit untuk bangun.
CPU kecil (0.1) dan RAM 512 MB: video panjang atau resolusi tinggi lambat atau gagal. MP3 dan kualitas rendah lebih ringan.
Jatah 750 jam contoh per bulan.
YouTube sering memblokir IP server hosting. Jika muncul error "Masuk untuk mengonfirmasi bahwa Anda bukan bot", gunakan cookie di atas atau jalankan backend di tempat lain.
Render dapat menangguhkan layanan gratis yang menghasilkan lalu lintas keluar sangat besar. Cocok untuk pemakaian pribadi atau demo, bukan layanan publik yang ramai.
Perbaiki yt-dlp secara berkala dengan deploy ulang ( pip install -U yt-dlpsaat build) karena situs sering berubah.

Tanggung jawab
Gunakan hanya untuk konten milik Anda sendiri atau yang Anda berhak simpan. Anda bertanggung jawab atas hak cipta dan syarat layanan situs asal, serta ketentuan Render dan Cloudflare. Jangan dipakai untuk konten ilegal, termasuk materi eksploitasi anak.

Lisensi
MIT
