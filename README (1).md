# vidpull

Web untuk mengunduh video dari link, ditenagai [yt-dlp](https://github.com/yt-dlp/yt-dlp) (YouTube, TikTok, Instagram, X, Facebook, Reddit, dan banyak situs lain, termasuk situs dewasa).

Arsitektur gratis, semuanya terhubung ke satu repo GitHub:

```
GitHub (kode)
 ├── web/      → Cloudflare Pages  (tampilan, statis)
 └── backend/  → Render free       (Flask + yt-dlp + ffmpeg)
```

Cloudflare Pages hanya bisa file statis, jadi proses unduh berjalan di Render.

## Deploy

### 1. Push ke GitHub
```bash
git init && git add . && git commit -m "vidpull"
git branch -M main
git remote add origin https://github.com/USERNAME/vidpull.git
git push -u origin main
```

### 2. Backend di Render
1. Daftar di [render.com](https://render.com), lalu **New → Blueprint** dan pilih repo ini. File `render.yaml` sudah mengatur semuanya (Docker, plan free).
2. Setelah jadi, catat alamatnya, misalnya `https://vidpull-api.onrender.com`.

### 3. Frontend di Cloudflare Pages
1. Edit `web/config.js`, isi `API_BASE` dengan alamat Render tadi, lalu commit dan push.
2. Di Cloudflare: **Workers & Pages → Create → Pages → Connect to Git**, pilih repo ini.
3. Pengaturan build:
   - Framework preset: **None**
   - Build command: *(kosongkan)*
   - Build output directory: **`web`**
4. Setelah terbit (misalnya `https://vidpull.pages.dev`), ubah `ALLOWED_ORIGIN` di Render (Environment) ke alamat itu supaya hanya situs Anda yang bisa memakai API.

Setiap `git push` akan otomatis memperbarui keduanya.

## Jalankan lokal
```bash
cd backend
pip install -r requirements.txt     # butuh ffmpeg terpasang
python app.py                        # API di http://localhost:8000
```
Lalu ubah `web/config.js` ke `http://localhost:8000` dan buka `web/index.html`.

## Konten 18+ / berbatas umur
- Situs dewasa yang didukung yt-dlp bisa dipakai langsung lewat link.
- Video berbatas umur di platform seperti YouTube atau X butuh login. Ekspor cookies dari akun **Anda sendiri**, lalu di Render tambahkan **Secret File** bernama `cookies.txt` dan env `COOKIES_FILE=/etc/secrets/cookies.txt`. Jangan commit file cookies ke GitHub.

## Batasan paket gratis
- Server tidur setelah 15 menit sepi dan butuh sekitar 1 menit untuk bangun.
- CPU kecil (0.1) dan RAM 512 MB: video panjang atau resolusi tinggi lambat atau gagal. MP3 dan kualitas rendah lebih ringan.
- Jatah 750 jam instance per bulan.
- YouTube sering memblokir IP server hosting. Jika muncul error "Sign in to confirm you're not a bot", pakai cookies di atas atau jalankan backend di tempat lain.
- Render dapat menangguhkan layanan gratis yang menghasilkan lalu lintas keluar sangat besar. Cocok untuk pemakaian pribadi atau demo, bukan layanan publik ramai.

Perbarui yt-dlp berkala dengan deploy ulang (`pip install -U yt-dlp` saat build) karena situs sering berubah.

## Tanggung jawab
Gunakan hanya untuk konten milik sendiri atau yang Anda berhak simpan. Anda bertanggung jawab atas hak cipta dan syarat layanan situs asal, serta ketentuan Render dan Cloudflare. Jangan dipakai untuk konten ilegal, termasuk materi eksploitasi anak.

## Lisensi
MIT
