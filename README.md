<div align="center">

# 🎨 SVG2EPS Converter

**Ubah satu folder penuh file SVG menjadi EPS hanya dengan satu klik.**
Dibuat khusus untuk kontributor stok vektor (Shutterstock dan sejenisnya).

![Platform](https://img.shields.io/badge/platform-Windows-0078D6?logo=windows&logoColor=white)
![Python](https://img.shields.io/badge/python-3.x-3776AB?logo=python&logoColor=white)
![Engine](https://img.shields.io/badge/engine-Inkscape-000000?logo=inkscape&logoColor=white)
![License](https://img.shields.io/badge/license-MIT-green)

</div>

---

## 📖 Tentang Aplikasi

**SVG2EPS Converter** adalah aplikasi desktop Windows untuk mengonversi file **SVG** ke **EPS** secara massal (batch). Aplikasi ini memakai **Inkscape** sebagai mesin konversi, sehingga hasilnya konsisten dan siap diunggah ke situs microstock.

Tidak perlu lagi membuka dan mengekspor file satu per satu. Pilih folder, klik **Convert**, selesai.

## ✨ Fitur Utama

- 📁 **Konversi satu folder sekaligus**: semua SVG dalam folder diproses otomatis.
- 🖱️ **Satu klik**: antarmuka sederhana, tidak perlu pengaturan rumit.
- 🧲 **Drag & drop**: seret folder atau file langsung ke jendela aplikasi.
- 📊 **Progress bar real-time** dan **laporan hasil** (berhasil / gagal) setelah proses selesai.
- 📐 **Mode ukuran otomatis 4–25 MP**: memastikan dimensi EPS memenuhi syarat Shutterstock.
- 🔍 **Deteksi Inkscape otomatis**: bila belum terpasang, aplikasi menampilkan tombol untuk mengunduhnya.
- 💾 **Installer Windows**: instal seperti aplikasi biasa, lengkap dengan ikon dan shortcut.
- 🔔 **Pemberitahuan update**: tombol pembaruan muncul saat ada versi baru di GitHub.
- ℹ️ **Halaman "Tentang"** berisi info pembuat, tautan donasi, dan media sosial.

## 📥 Instalasi

### Untuk Pengguna

1. Unduh installer terbaru dari halaman [**Releases**](../../releases/latest).
2. Jalankan `SVG2EPS-Converter-Setup.exe` lalu ikuti petunjuk instalasi.
3. Pasang **[Inkscape](https://inkscape.org/release/)** bila belum ada (aplikasi akan memberi tahu dan menyediakan tombol unduh).
4. Buka **SVG2EPS Converter** dari Start Menu atau shortcut desktop.

> 💡 Inkscape belum dibundel di dalam aplikasi, jadi pastikan sudah terpasang di PC Anda.

## 🚀 Cara Pakai

1. Buka aplikasi.
2. Pilih **folder berisi file SVG** (atau seret ke jendela aplikasi).
3. Tentukan folder tujuan hasil EPS.
4. Klik **Convert** dan tunggu progress selesai.
5. Periksa **laporan hasil**, lalu unggah file EPS Anda.

## 🛠️ Persyaratan Sistem

| Komponen | Keterangan |
|----------|-----------|
| Sistem operasi | Windows 10 / 11 |
| Dependensi | [Inkscape](https://inkscape.org) (terpasang di PC) |
| Ruang disk | ± 100 MB (di luar Inkscape) |

## 👨‍💻 Untuk Developer

### Menjalankan dari source

```bash
git clone https://github.com/USERNAME/svg2eps-converter.git
cd svg2eps-converter
pip install -r requirements.txt
python main.py
```

### Build menjadi .exe

```bash
pyinstaller --noconsole --onefile --icon=icon.ico --name "SVG2EPS-Converter" main.py
```

### Membuat installer

Buka file `installer.iss` dengan **Inno Setup**, lalu klik **Compile**. Installer akan muncul di folder `Output/`.

### Teknologi

- **Python** + **Tkinter** untuk antarmuka
- **Inkscape CLI** untuk proses konversi
- **PyInstaller** untuk membuat `.exe`
- **Inno Setup** untuk installer Windows

## 🗺️ Roadmap

- [x] Konversi batch SVG → EPS
- [x] Progress bar dan laporan hasil
- [x] Drag & drop
- [x] Mode ukuran otomatis 4–25 MP (Shutterstock)
- [x] Halaman Tentang, donasi, dan media sosial
- [x] Pemberitahuan update via GitHub
- [ ] Tampilan modern dan **mode gelap**
- [ ] Opsi "abaikan filter" agar hasil mirip Illustrator EPS 10
- [ ] Opsi khusus **Vecteezy** (tanpa objek raster tertanam)

## ❓ Pertanyaan Umum

**Apakah hasil EPS bisa diunggah ke Shutterstock?**
Ya. Gunakan mode ukuran otomatis 4–25 MP agar dimensi memenuhi syarat.

**Kenapa EPS saya ditolak Vecteezy dengan pesan "embedded raster objects"?**
Itu terjadi ketika ada elemen yang dirasterisasi (misalnya filter atau efek). Opsi khusus Vecteezy sedang disiapkan. Sementara itu, hindari filter, blur, dan efek bayangan di file SVG.

**Aplikasi tidak menemukan Inkscape.**
Pastikan Inkscape sudah terpasang, lalu buka ulang aplikasi.

## 🤝 Kontribusi

Saran, laporan bug, dan pull request sangat diterima.

1. Fork repositori ini
2. Buat branch fitur: `git checkout -b fitur-baru`
3. Commit perubahan: `git commit -m "Tambah fitur baru"`
4. Push: `git push origin fitur-baru`
5. Buka Pull Request

Menemukan bug? Laporkan lewat [Issues](../../issues).

## ❤️ Dukung Pengembangan

Jika aplikasi ini membantu pekerjaan Anda, dukungan Anda sangat berarti:

- ☕ Donasi: `[LINK_DONASI_ANDA](https://saweria.co/Doniiskha)`
- 📸 Instagram: `[LINK_INSTAGRAM_AND](https://www.instagram.com/doniiskha?evlk=MTZ1ZHY3Mm9xbTZ1OQ==)A`
- ▶️ YouTube: `[LINK_YOUTUBE_ANDA](https://www.youtube.com/channel/UCyGIusGTuunhb0fnEwb-H7Q)`

## 📄 Lisensi

Dirilis di bawah lisensi [MIT](LICENSE).

---

<div align="center">

Dibuat dengan ❤️ oleh **Abukania**

</div>
