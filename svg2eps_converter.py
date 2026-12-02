"""
SVG to EPS Batch Converter
Konversi satu folder SVG menjadi EPS dengan mesin Inkscape (versi 1.0 ke atas).
"""
import csv
import json
import math
import os
import queue
import re
import shutil
import subprocess
import sys
import threading
import time
import urllib.request
import uuid
import tkinter as tk
import webbrowser
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from tkinter import filedialog, messagebox, ttk
from tkinter import font as tkfont

try:  # drag & drop (pip install tkinterdnd2)
    from tkinterdnd2 import DND_FILES, TkinterDnD
    BaseTk = TkinterDnD.Tk
    HAS_DND = True
except Exception:  # noqa: BLE001
    BaseTk = tk.Tk
    HAS_DND = False


def resource_path(name):
    """Lokasi file bawaan, baik saat dijalankan biasa maupun sebagai .exe PyInstaller."""
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, name)


APP_NAME = "SVG to EPS Converter By Doni"
APP_VERSION = "1.7"
INKSCAPE_URL = "https://inkscape.org/release/"
# Pembaruan otomatis lewat GitHub Releases. Ganti USERNAME/NAMA-REPO dengan milik Anda,
# contoh: "doniiskha/svg2eps-converter". Repositori harus PUBLIK.
# Selama masih berawalan USERNAME, pengecekan pembaruan dimatikan.
GITHUB_REPO = "USERNAME/svg2eps-converter"

# ======== UBAH BAGIAN INI SESUAI IDENTITAS ANDA ========
AUTHOR = "DONI ISKHA APPS"
CONTACT = "doniiskha84@gmail.com"
WEBSITE = ""            # opsional, contoh: "https://situsanda.com" (kosongkan jika tidak ada)
COPYRIGHT_YEAR = 2026

# Isi URL lengkap (diawali https://) untuk yang Anda punya. Yang dikosongkan
# ("") tidak akan ditampilkan. Boleh tambah baris baru dengan format yang sama.
DONATE_LINKS = [
    ("Saweria", "https://saweria.co/Doniiskha"),      # contoh: "https://saweria.co/namaanda"
    ("Trakteer", ""),     # contoh: "https://trakteer.id/namaanda"
    ("Ko-fi", ""),        # contoh: "https://ko-fi.com/namaanda"
    ("PayPal", ""),       # contoh: "https://paypal.me/namaanda"
]
SOCIAL_LINKS = [
    ("Instagram", "https://www.instagram.com/doniiskha?evlk=MTZ1ZHY3Mm9xbTZ1OQ=="),    # contoh: "https://instagram.com/namaanda"
    ("YouTube", "https://www.youtube.com/channel/UCyGIusGTuunhb0fnEwb-H7Q"),
    ("Facebook", "https://www.facebook.com/share/1CtaFm7FfV/"),
    ("TikTok", ""),
    ("Telegram", ""),
    ("WhatsApp", "https://wa.me/6282218919857"),     # contoh: "https://wa.me/628123456789"
    ("GitHub", ""),
]
DONATE_MESSAGE = ("Aplikasi ini gratis dipakai. Jika bermanfaat dan Anda ingin mendukung "
                  "pengembangan berikutnya, Anda bisa berdonasi secara sukarela lewat "
                  "tautan di bawah. Terima kasih banyak!")
# =======================================================


def active_links(links):
    """Hanya tautan http(s) yang URL-nya sudah diisi."""
    return [(n, u.strip()) for n, u in links
            if u and u.strip().lower().startswith(("http://", "https://"))]


def open_link(url):
    if url.lower().startswith(("http://", "https://")):
        webbrowser.open(url)


ABOUT_TEXT = f"""{APP_NAME} v{APP_VERSION}

Aplikasi untuk mengonversi satu folder file SVG menjadi EPS sekaligus hanya dengan satu klik, \
memakai mesin Inkscape. Cocok untuk menyiapkan file vektor untuk stok (Shutterstock dan sejenisnya).

Fitur utama
• Konversi massal satu folder (opsional beserta subfolder)
• Progress bar, log berwarna, dan laporan hasil (CSV)
• Drag & drop folder
• Mode Syarat Stock: ukuran EPS otomatis 4–25 MP
• Proses paralel agar lebih cepat
• Tampilan modern dengan mode terang dan mode gelap
• Pemberitahuan pembaruan otomatis (lewat GitHub)
• Mode Vecteezy: abaikan filter dan periksa objek raster pada EPS

Dibuat oleh : {AUTHOR}
Kontak      : {CONTACT}""" + (f"\nSitus       : {WEBSITE}" if WEBSITE else "") + f"""

© {COPYRIGHT_YEAR} {AUTHOR}. Semua hak dilindungi."""

HELP_TEXT = """Cara memakai

1. Tarik folder berisi SVG ke kotak di bagian atas (atau klik kotak itu / tombol "Pilih...").
2. (Opsional) Pilih folder tujuan EPS. Jika kosong, hasil disimpan di subfolder "EPS".
3. Atur opsi bila perlu. Untuk Shutterstock biarkan "Syarat Stock" dan
   "Pangkas kanvas" tetap aktif.
4. Klik KONVERSI SEKARANG dan pantau progress-nya.
5. Setelah selesai, klik "Buka folder hasil". Laporan CSV tersimpan otomatis
   di folder hasil.

Catatan
• Tombol "Mode gelap / Mode terang" di pojok kanan atas mengganti tema; pilihan tersimpan.
• Mode Vecteezy: filter (blur/bayangan) tidak dirasterisasi dan setiap EPS diperiksa. File bertanda RASTER akan ditolak Vecteezy (penyebab lain: gambar bitmap, transparansi, mask); ubah di editor lalu ekspor ulang SVG.
• Inkscape 1.x harus terpasang. Jika belum, klik tombol "Unduh Inkscape".
• Jika terjadi error saat proses paralel, turunkan "Proses paralel" ke 1.
• Persyaratan stok bisa berubah, selalu cek halaman contributor situs tujuan."""

LICENSE_TEXT = f"""Pemberitahuan pihak ketiga

Konversi dilakukan oleh Inkscape (https://inkscape.org), perangkat lunak bebas \
berlisensi GNU GPL. Inkscape tidak dibundel dalam aplikasi ini; pengguna memasangnya sendiri.

Aplikasi ini dibangun dengan Python, Tkinter, dan tkinterdnd2.

{APP_NAME} adalah karya independen dan tidak berafiliasi dengan, \
disponsori, atau didukung oleh Inkscape, Shutterstock, maupun pihak lain mana pun.
Nama dan merek dagang milik pemiliknya masing-masing.

Aplikasi ini disediakan "apa adanya" tanpa jaminan apa pun. Pengguna bertanggung jawab \
memeriksa hasil konversi dan memastikan file memenuhi persyaratan platform tujuan."""
SETTINGS_FILE = os.path.join(os.path.expanduser("~"), ".svg2eps_settings.json")
TIMEOUT_PER_FILE = 180  # detik
NO_WINDOW = 0x08000000 if os.name == "nt" else 0


# ---------------------------------------------------------------- Inkscape
def find_inkscape(saved_path=""):
    """Cari lokasi inkscape.com / inkscape.exe."""
    candidates = []
    if saved_path:
        candidates.append(saved_path)

    for name in ("inkscape.com", "inkscape.exe", "inkscape"):
        found = shutil.which(name)
        if found:
            candidates.append(found)

    roots = [
        os.environ.get("ProgramFiles", r"C:\Program Files"),
        os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)"),
        os.path.join(os.environ.get("LOCALAPPDATA", ""), "Programs"),
    ]
    for root in roots:
        for exe in ("inkscape.com", "inkscape.exe"):
            candidates.append(os.path.join(root, "Inkscape", "bin", exe))

    for c in candidates:
        if c and os.path.isfile(c):
            return c
    return ""


def inkscape_version(path):
    try:
        out = subprocess.run(
            [path, "--version"], capture_output=True, text=True,
            timeout=60, creationflags=NO_WINDOW,
        )
        return (out.stdout or out.stderr).strip().splitlines()[0]
    except Exception:
        return ""


# Syarat Shutterstock untuk EPS: ukuran gambar (bounding box) 4 - 25 MP, file maks 100 MB.
# 1 point EPS dihitung sebagai 1 piksel.
STOCK_MIN_MP = 4.0
STOCK_MAX_MP = 25.0
STOCK_TRIGGER_MIN = 4.3   # di bawah ini diperbesar (ada margin pengaman)
STOCK_TRIGGER_MAX = 24.0  # di atas ini diperkecil
STOCK_MAX_FILE_MB = 100

_UNIT_TO_PX = {"": 1.0, "px": 1.0, "pt": 96 / 72, "pc": 16.0, "mm": 96 / 25.4,
               "cm": 96 / 2.54, "in": 96.0, "q": 96 / 101.6}
_ROOT_RE = re.compile(r"<svg\b[^>]*>", re.S | re.I)


def _attr(tag, name):
    m = re.search(r"\s" + name + r"\s*=\s*(\"([^\"]*)\"|'([^']*)')", tag)
    if not m:
        return None
    return m.group(2) if m.group(2) is not None else m.group(3)


def _length_px(text):
    """'500', '500px', '10cm' -> px. Persen / tidak valid -> None."""
    if not text:
        return None
    m = re.match(r"^\s*([+-]?[0-9]*\.?[0-9]+(?:[eE][+-]?[0-9]+)?)\s*([a-zA-Z%]*)\s*$", text)
    if not m or m.group(2) == "%":
        return None
    unit = m.group(2).lower()
    if unit not in _UNIT_TO_PX:
        return None
    return float(m.group(1)) * _UNIT_TO_PX[unit]


def scale_svg_text(text, factor):
    """Skalakan SVG dengan mengubah width/height (dalam pt) pada tag <svg>.
    viewBox dipertahankan sehingga seluruh isi ikut membesar. Return None jika gagal."""
    m = _ROOT_RE.search(text)
    if not m:
        return None
    tag = m.group(0)

    vb = None
    vb_raw = _attr(tag, "viewBox")
    if vb_raw:
        try:
            nums = [float(x) for x in re.split(r"[\s,]+", vb_raw.strip())]
            if len(nums) == 4 and nums[2] > 0 and nums[3] > 0:
                vb = nums
        except ValueError:
            vb = None

    w_px = _length_px(_attr(tag, "width"))
    h_px = _length_px(_attr(tag, "height"))
    if w_px is None and vb:
        w_px = vb[2]
    if h_px is None and vb:
        h_px = vb[3]
    if not w_px or not h_px:
        return None
    if vb is None:
        vb = [0, 0, w_px, h_px]

    new_w = w_px * 0.75 * factor  # px -> pt, lalu skala
    new_h = h_px * 0.75 * factor

    for name in ("width", "height", "viewBox"):
        tag = re.sub(r"\s" + name + r"\s*=\s*(\"[^\"]*\"|'[^']*')", "", tag)
    add = (f' width="{new_w:.4f}pt" height="{new_h:.4f}pt" '
           f'viewBox="{vb[0]:g} {vb[1]:g} {vb[2]:g} {vb[3]:g}"')
    self_closing = tag.rstrip().endswith("/>")
    tag = re.sub(r"\s*/?>$", "", tag) + add + ("/>" if self_closing else ">")
    return text[:m.start()] + tag + text[m.end():]


def read_eps_size(path):
    """Baca ukuran gambar (lebar, tinggi dalam point) dari header EPS."""
    try:
        with open(path, "rb") as f:
            head = f.read(8192).decode("latin-1", errors="replace")
    except OSError:
        return None
    for key in ("HiResBoundingBox", "BoundingBox"):
        m = re.search(r"%%" + key + r":\s*([-\d.]+)\s+([-\d.]+)\s+([-\d.]+)\s+([-\d.]+)", head)
        if m:
            x1, y1, x2, y2 = (float(v) for v in m.groups())
            if x2 > x1 and y2 > y1:
                return x2 - x1, y2 - y1
    return None


# Penanda objek bitmap pada keluaran PostScript Cairo/Inkscape (gambar = "<< /ImageType 1 ... >> image").
RASTER_MARKERS = (b"/ImageType",)


def eps_has_raster(path):
    """True bila EPS memuat objek bitmap. Penyebab umum: filter (blur/bayangan),
    transparansi, mask, atau gambar <image> tersemat di SVG."""
    keep = max(len(m) for m in RASTER_MARKERS)
    try:
        with open(path, "rb") as f:
            tail = b""
            while True:
                chunk = f.read(4 * 1024 * 1024)
                if not chunk:
                    return False
                data = tail + chunk
                if any(m in data for m in RASTER_MARKERS):
                    return True
                tail = data[-keep:]
    except OSError:
        return False


def raster_hints(src):
    """Tebakan penyebab raster dari isi SVG (hanya petunjuk untuk pengguna)."""
    try:
        with open(src, "rb") as f:
            text = f.read().decode("utf-8", errors="ignore")
    except OSError:
        return ""
    hints = []
    if re.search(r"<image\b", text, re.I):
        hints.append("gambar bitmap tersemat")
    if re.search(r"<filter\b|filter\s*[:=]", text, re.I):
        hints.append("efek filter")
    if re.search(r"<mask\b|\bmask\s*[:=]", text, re.I):
        hints.append("mask")
    vals = re.findall(r"opacity\s*[:=]\s*[\"']?([0-9]*\.?[0-9]+)", text, re.I)
    if any(float(v) < 1 for v in vals):
        hints.append("transparansi (opacity)")
    return ", ".join(hints)


def inkscape_supports(inkscape, flag):
    """True bila Inkscape mengenal opsi tsb; True juga bila tidak bisa dipastikan."""
    got_output = False
    for arg in ("--help-all", "--help"):
        try:
            res = subprocess.run([inkscape, arg], capture_output=True, text=True,
                                 timeout=30, creationflags=NO_WINDOW)
        except Exception:  # noqa: BLE001
            return True
        out = (res.stdout or "") + (res.stderr or "")
        if flag in out:
            return True
        got_output = got_output or bool(out.strip())
    return not got_output


def _run_inkscape(inkscape, src, dst, opts):
    """Jalankan Inkscape sekali. Return (ok, pesan_error)."""
    cmd = [inkscape, src, "--export-type=eps", f"--export-filename={dst}",
           f"--export-ps-level={opts['ps_level']}"]
    if opts.get("text_to_path"):
        cmd.append("--export-text-to-path")
    if opts.get("area_drawing"):
        cmd.append("--export-area-drawing")  # ukuran EPS = ukuran gambar
    if opts.get("ignore_filters"):
        cmd.append("--export-ignore-filters")  # filter tidak dirasterisasi ke dalam EPS
    try:
        res = subprocess.run(cmd, capture_output=True, text=True,
                             timeout=TIMEOUT_PER_FILE, creationflags=NO_WINDOW)
    except subprocess.TimeoutExpired:
        return False, f"Timeout > {TIMEOUT_PER_FILE} detik"
    except Exception as e:  # noqa: BLE001
        return False, str(e)
    if res.returncode == 0 and os.path.isfile(dst) and os.path.getsize(dst) > 0:
        return True, ""
    err = (res.stderr or res.stdout or "Output kosong").strip().splitlines()
    return False, (err[-1] if err else "Gagal")


def _make_scaled_copy(src, factor):
    """Buat salinan SVG yang diskalakan; return path sementara atau None."""
    try:
        with open(src, "rb") as f:
            text = f.read().decode("utf-8", errors="surrogateescape")
        new_text = scale_svg_text(text, factor)
        if new_text is None:
            return None
        data = new_text.encode("utf-8", errors="surrogateescape")
    except OSError:
        return None
    name = f".__s2e_{uuid.uuid4().hex[:8]}.svg"
    # utamakan folder yang sama (agar gambar tertaut tetap ketemu), cadangan: folder temp
    for folder in (os.path.dirname(src), os.environ.get("TEMP", "") or "/tmp"):
        try:
            tmp = os.path.join(folder, name)
            with open(tmp, "wb") as f:
                f.write(data)
            return tmp
        except OSError:
            continue
    return None


def _convert_core(inkscape, src, dst, opts, stop_event):
    """Konversi satu file. Return (status, pesan, durasi)."""
    t0 = time.time()
    if stop_event.is_set():
        return "BATAL", "Dibatalkan pengguna", 0.0
    if os.path.exists(dst) and not opts["overwrite"]:
        return "DILEWATI", "File EPS sudah ada", 0.0

    os.makedirs(os.path.dirname(dst), exist_ok=True)
    ok, err = _run_inkscape(inkscape, src, dst, opts)
    if not ok:
        return "GAGAL", err, time.time() - t0
    if not opts.get("stock"):
        return "BERHASIL", "OK", time.time() - t0

    # ---- mode Syarat Stock: pastikan 4 - 25 MP
    size = read_eps_size(dst)
    if size is None:
        return "BERHASIL", "OK (ukuran EPS tidak terbaca, cek manual)", time.time() - t0
    mp = size[0] * size[1] / 1e6
    note = ""
    if mp < STOCK_TRIGGER_MIN or mp > STOCK_TRIGGER_MAX:
        target = max(STOCK_MIN_MP + 0.5, min(STOCK_MAX_MP - 1.0, float(opts["target_mp"])))
        factor = math.sqrt(target / mp)
        tmp = _make_scaled_copy(src, factor)
        if tmp is None:
            return ("GAGAL", f"Ukuran {mp:.2f} MP (di luar 4-25 MP) dan SVG tidak punya "
                    "ukuran/viewBox sehingga tidak bisa diskalakan otomatis",
                    time.time() - t0)
        try:
            ok, err = _run_inkscape(inkscape, tmp, dst, opts)
        finally:
            try:
                os.remove(tmp)
            except OSError:
                pass
        if not ok:
            return "GAGAL", err, time.time() - t0
        size = read_eps_size(dst) or size
        new_mp = size[0] * size[1] / 1e6
        note = f" (diskalakan {factor:.2f}x dari {mp:.2f} MP)"
        mp = new_mp

    file_mb = os.path.getsize(dst) / 1048576
    if mp < STOCK_MIN_MP or mp > STOCK_MAX_MP:
        return "GAGAL", f"Ukuran {mp:.2f} MP masih di luar 4-25 MP", time.time() - t0
    if file_mb > STOCK_MAX_FILE_MB:
        return "GAGAL", f"File {file_mb:.0f} MB melebihi batas {STOCK_MAX_FILE_MB} MB", time.time() - t0
    return "BERHASIL", f"OK - {mp:.2f} MP{note}", time.time() - t0


def convert_one(inkscape, src, dst, opts, stop_event):
    """Konversi satu file + (mode Vecteezy) periksa bahwa EPS tidak berisi raster."""
    status, msg, dt = _convert_core(inkscape, src, dst, opts, stop_event)
    if status == "BERHASIL" and opts.get("check_raster") and eps_has_raster(dst):
        hints = raster_hints(src)
        cause = f" Kemungkinan penyebab: {hints}." if hints else ""
        return ("RASTER", "EPS berisi objek raster, akan ditolak Vecteezy." + cause +
                " Ubah bagian itu di editor lalu ekspor ulang SVG.", dt)
    return status, msg, dt



# ------------------------------------------------------------ Pembaruan (GitHub)
def update_enabled():
    return "/" in GITHUB_REPO and not GITHUB_REPO.upper().startswith("USERNAME")


def parse_version(text):
    """'v1.7' / '1.7.2' -> (1, 7, 2) agar bisa dibandingkan."""
    nums = re.findall(r"\d+", text or "")
    return tuple(int(n) for n in nums[:4]) or (0,)


def fetch_latest_release(repo, timeout=8):
    """Ambil rilis terbaru dari GitHub. Return dict, atau lempar exception bila gagal."""
    req = urllib.request.Request(
        f"https://api.github.com/repos/{repo}/releases/latest",
        headers={"User-Agent": "SVG2EPS-Converter", "Accept": "application/vnd.github+json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        data = json.loads(r.read().decode("utf-8"))
    tag = str(data.get("tag_name", ""))
    exes = [a for a in data.get("assets", [])
            if str(a.get("name", "")).lower().endswith(".exe")]
    link = ""
    for a in exes:  # utamakan installer (nama mengandung "setup")
        if "setup" in a["name"].lower():
            link = a.get("browser_download_url", "")
            break
    if not link and exes:
        link = exes[0].get("browser_download_url", "")
    page = data.get("html_url", "")
    return {"version": tag.lstrip("vV"), "page": page, "download": link or page,
            "notes": (data.get("body") or "").strip()}


# --------------------------------------------------------------------- GUI
PALETTES = {
    "light": {
        "bg": "#f4f6fa", "card": "#ffffff", "card2": "#eaeef5",
        "border": "#dfe4ec", "border_strong": "#c5ccd8",
        "text": "#1b2330", "muted": "#6b7686",
        "accent": "#2563eb", "accent_fg": "#ffffff", "accent_hover": "#1d4ed8",
        "accent_press": "#1e40af", "accent_dis": "#a9bff5", "accent_dis_fg": "#f1f5ff",
        "btn_hover": "#dde3ee", "btn_press": "#cfd7e6",
        "field": "#ffffff", "trough": "#e1e6ef", "log_bg": "#fafbfd",
        "drop_bg": "#eef3ff", "drop_hover": "#dce8ff", "drop_border": "#9db8f2",
        "drop_fg": "#1f56d8",
        "ok": "#1a7f37", "err": "#c62828", "warn": "#a15c00",
    },
    "dark": {
        "bg": "#14171c", "card": "#1c2027", "card2": "#272d36",
        "border": "#2b313b", "border_strong": "#3a424f",
        "text": "#e7eaf0", "muted": "#8d97a7",
        "accent": "#4f8cff", "accent_fg": "#0a1220", "accent_hover": "#6a9dff",
        "accent_press": "#3f78e6", "accent_dis": "#2c3d5e", "accent_dis_fg": "#7f8da8",
        "btn_hover": "#313845", "btn_press": "#3a4352",
        "field": "#12151a", "trough": "#2a303a", "log_bg": "#101318",
        "drop_bg": "#18233a", "drop_hover": "#22335a", "drop_border": "#35508a",
        "drop_fg": "#8bb7ff",
        "ok": "#4cc38a", "err": "#ff7a7a", "warn": "#e5a54b",
    },
}


def windows_prefers_dark():
    """True bila Windows diatur ke mode gelap (untuk aplikasi)."""
    if os.name != "nt":
        return False
    try:
        import winreg
        key = r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize"
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, key) as k:
            return winreg.QueryValueEx(k, "AppsUseLightTheme")[0] == 0
    except Exception:  # noqa: BLE001
        return False


class App(BaseTk):
    def __init__(self):
        super().__init__()
        self.title(f"{APP_NAME} v{APP_VERSION}")
        try:
            self.iconbitmap(resource_path("icon.ico"))
        except Exception:  # noqa: BLE001
            pass
        self.geometry("880x820")
        self.minsize(780, 660)

        self.q = queue.Queue()
        self.stop_event = threading.Event()
        self.worker = None
        self.results = []
        self.total = 0
        self.done = 0

        s = self.load_settings()
        saved_theme = s.get("theme", "")
        if saved_theme in PALETTES:
            self.theme_name = saved_theme
        else:  # belum pernah dipilih: ikuti tema Windows
            self.theme_name = "dark" if windows_prefers_dark() else "light"
        self.pal = PALETTES[self.theme_name]
        self._themed = []       # (widget, {opsi: kunci palet}) untuk diwarnai ulang
        self._ink_good = None
        self._ink_text = ""
        self.skip_version = s.get("skip_version", "")
        self._update_info = None

        self.var_in = tk.StringVar(value=s.get("input", ""))
        self.var_out = tk.StringVar(value=s.get("output", ""))
        self.var_ink = tk.StringVar(value=find_inkscape(s.get("inkscape", "")))
        self.var_sub = tk.BooleanVar(value=s.get("subfolders", False))
        self.var_over = tk.BooleanVar(value=s.get("overwrite", True))
        self.var_text = tk.BooleanVar(value=s.get("text_to_path", True))
        self.var_ps = tk.StringVar(value=str(s.get("ps_level", "3")))
        self.var_jobs = tk.IntVar(value=s.get("jobs", 2))
        self.var_stock = tk.BooleanVar(value=s.get("stock", True))
        self.var_target = tk.DoubleVar(value=s.get("target_mp", 6.0))
        self.var_crop = tk.BooleanVar(value=s.get("area_drawing", True))
        self.var_vecteezy = tk.BooleanVar(value=s.get("vecteezy", True))

        self.setup_fonts()
        self.build_ui()
        self.setup_dnd()
        self.check_inkscape()
        self.bind("<FocusIn>", lambda e: (not self.inkscape_ok()) and self.check_inkscape())
        self.after(100, self.poll_queue)
        self.after(1500, self.check_update)  # cek pembaruan di latar belakang
        self.protocol("WM_DELETE_WINDOW", self.on_close)

    # ---------- settings
    def load_settings(self):
        try:
            with open(SETTINGS_FILE, encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {}

    def save_settings(self):
        data = {
            "input": self.var_in.get(), "output": self.var_out.get(),
            "inkscape": self.var_ink.get(), "subfolders": self.var_sub.get(),
            "overwrite": self.var_over.get(), "text_to_path": self.var_text.get(),
            "ps_level": self.var_ps.get(), "jobs": self.var_jobs.get(),
            "stock": self.var_stock.get(), "target_mp": self.var_target.get(),
            "area_drawing": self.var_crop.get(), "theme": self.theme_name,
            "skip_version": self.skip_version, "vecteezy": self.var_vecteezy.get(),
        }
        try:
            with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)
        except Exception:
            pass

    # ---------- tema
    def setup_fonts(self):
        if os.name != "nt":
            return
        for name in ("TkDefaultFont", "TkTextFont", "TkMenuFont", "TkHeadingFont"):
            try:
                tkfont.nametofont(name).configure(family="Segoe UI", size=10)
            except tk.TclError:
                pass

    def reg(self, widget, **opts):
        """Daftarkan widget tk biasa agar warnanya ikut berganti saat tema diubah."""
        self._themed.append((widget, opts))
        return widget

    def set_titlebar(self, win):
        """Bilah judul Windows ikut gelap/terang (Windows 10 build 18985+ / 11)."""
        if os.name != "nt":
            return
        try:
            import ctypes
            win.update_idletasks()
            hwnd = ctypes.windll.user32.GetParent(win.winfo_id())
            val = ctypes.c_int(1 if self.theme_name == "dark" else 0)
            for attr in (20, 19):
                if ctypes.windll.dwmapi.DwmSetWindowAttribute(
                        hwnd, attr, ctypes.byref(val), ctypes.sizeof(val)) == 0:
                    break
        except Exception:  # noqa: BLE001
            pass

    def apply_theme(self):
        p = self.pal
        st = ttk.Style(self)
        bg, card, card2 = p["bg"], p["card"], p["card2"]

        st.configure(".", background=bg, foreground=p["text"], fieldbackground=p["field"],
                     bordercolor=p["border"], troughcolor=p["trough"], focuscolor=bg,
                     insertcolor=p["text"], selectbackground=p["accent"],
                     selectforeground=p["accent_fg"])

        # --- bingkai & label
        st.configure("TFrame", background=bg)
        st.configure("Card.TFrame", background=card)
        st.configure("TLabel", background=bg, foreground=p["text"])
        st.configure("Title.TLabel", font=("Segoe UI", 15, "bold"))
        st.configure("Muted.TLabel", foreground=p["muted"])
        st.configure("Card.TLabel", background=card)
        st.configure("CardTitle.TLabel", background=card, font=("Segoe UI", 10, "bold"))
        st.configure("CardMuted.TLabel", background=card, foreground=p["muted"])
        st.configure("TSeparator", background=p["border"])
        st.configure("Banner.TFrame", background=p["drop_bg"])
        st.configure("Banner.TLabel", background=p["drop_bg"], foreground=p["text"])

        # --- tombol
        flat = dict(relief="flat", borderwidth=1)
        st.configure("TButton", background=card2, foreground=p["text"],
                     bordercolor=p["border_strong"], lightcolor=card2, darkcolor=card2,
                     focuscolor=card2, padding=(12, 6), **flat)
        st.map("TButton",
               background=[("disabled", bg), ("pressed", p["btn_press"]), ("active", p["btn_hover"])],
               lightcolor=[("disabled", bg), ("pressed", p["btn_press"]), ("active", p["btn_hover"])],
               darkcolor=[("disabled", bg), ("pressed", p["btn_press"]), ("active", p["btn_hover"])],
               foreground=[("disabled", p["muted"])],
               bordercolor=[("disabled", p["border"]), ("active", p["accent"])])
        st.configure("Stop.TButton", padding=(18, 10))
        st.configure("Accent.TButton", background=p["accent"], foreground=p["accent_fg"],
                     bordercolor=p["accent"], lightcolor=p["accent"], darkcolor=p["accent"],
                     focuscolor=p["accent"], font=("Segoe UI", 12, "bold"),
                     padding=(18, 10), **flat)
        st.map("Accent.TButton",
               background=[("disabled", p["accent_dis"]), ("pressed", p["accent_press"]),
                           ("active", p["accent_hover"])],
               lightcolor=[("disabled", p["accent_dis"]), ("pressed", p["accent_press"]),
                           ("active", p["accent_hover"])],
               darkcolor=[("disabled", p["accent_dis"]), ("pressed", p["accent_press"]),
                          ("active", p["accent_hover"])],
               foreground=[("disabled", p["accent_dis_fg"])],
               bordercolor=[("disabled", p["accent_dis"]), ("pressed", p["accent_press"]),
                            ("active", p["accent_hover"])])
        st.configure("Update.Accent.TButton", font=("Segoe UI", 10, "bold"), padding=(12, 5))
        st.configure("TMenubutton", background=card2, foreground=p["text"],
                     bordercolor=p["border_strong"], arrowcolor=p["text"],
                     padding=(12, 6), **flat)
        st.map("TMenubutton", background=[("active", p["btn_hover"])],
               bordercolor=[("active", p["accent"])])

        # --- kotak centang
        for name, bgc in (("TCheckbutton", bg), ("Card.TCheckbutton", card)):
            st.configure(name, background=bgc, foreground=p["text"], focuscolor=bgc,
                         indicatorbackground=p["field"], indicatorforeground=p["accent_fg"],
                         indicatorcolor=p["field"], upperbordercolor=p["border_strong"],
                         lowerbordercolor=p["border_strong"], padding=3)
            st.map(name,
                   background=[("active", bgc)],
                   foreground=[("disabled", p["muted"])],
                   indicatorbackground=[("selected", p["accent"]), ("!selected", p["field"])],
                   indicatorcolor=[("selected", p["accent"]), ("!selected", p["field"])],
                   indicatorforeground=[("selected", p["accent_fg"])])

        # --- isian
        st.configure("TEntry", fieldbackground=p["field"], foreground=p["text"],
                     bordercolor=p["border_strong"], lightcolor=p["field"],
                     darkcolor=p["field"], insertcolor=p["text"], padding=(6, 5))
        st.map("TEntry", bordercolor=[("focus", p["accent"])],
               lightcolor=[("focus", p["accent"])], darkcolor=[("focus", p["accent"])])
        for name in ("TCombobox", "TSpinbox"):
            st.configure(name, fieldbackground=p["field"], background=card2,
                         foreground=p["text"], bordercolor=p["border_strong"],
                         lightcolor=p["field"], darkcolor=p["field"], arrowcolor=p["text"],
                         insertcolor=p["text"], selectbackground=p["accent"],
                         selectforeground=p["accent_fg"], padding=(6, 4))
            st.map(name, fieldbackground=[("readonly", p["field"]), ("disabled", bg)],
                   foreground=[("disabled", p["muted"])],
                   background=[("active", p["btn_hover"])],
                   bordercolor=[("focus", p["accent"])],
                   arrowcolor=[("disabled", p["muted"])])
        st.map("TCombobox", selectbackground=[("readonly", p["field"])],
               selectforeground=[("readonly", p["text"])])
        # daftar pilihan combobox (bukan widget ttk)
        self.option_add("*TCombobox*Listbox.background", p["field"])
        self.option_add("*TCombobox*Listbox.foreground", p["text"])
        self.option_add("*TCombobox*Listbox.selectBackground", p["accent"])
        self.option_add("*TCombobox*Listbox.selectForeground", p["accent_fg"])
        try:
            lb = f"{self.cmb_ps}.popdown.f.l"
            for opt, key in (("background", "field"), ("foreground", "text"),
                             ("selectbackground", "accent"), ("selectforeground", "accent_fg")):
                self.tk.call(lb, "configure", f"-{opt}", p[key])
        except tk.TclError:
            pass

        # --- progress, scrollbar, tab
        st.configure("TProgressbar", background=p["accent"], troughcolor=p["trough"],
                     bordercolor=p["trough"], lightcolor=p["accent"],
                     darkcolor=p["accent"], thickness=10)
        st.configure("TScrollbar", background=card2, troughcolor=p["log_bg"],
                     bordercolor=p["log_bg"], arrowcolor=p["muted"],
                     lightcolor=card2, darkcolor=card2, relief="flat")
        st.map("TScrollbar", background=[("active", p["btn_hover"])])
        st.configure("TNotebook", background=bg, bordercolor=p["border"],
                     borderwidth=1, tabmargins=(0, 0, 0, 0))
        st.configure("TNotebook.Tab", background=card2, foreground=p["muted"],
                     padding=(14, 7), bordercolor=p["border"],
                     lightcolor=card2, darkcolor=card2)
        st.map("TNotebook.Tab",
               background=[("selected", card)], foreground=[("selected", p["text"])],
               lightcolor=[("selected", card)], darkcolor=[("selected", card)])

        # --- widget tk biasa
        self.configure(bg=bg)
        for w, opts in self._themed:
            try:
                w.configure(**{k: p[v] for k, v in opts.items()})
            except tk.TclError:
                pass
        self.menu_help.configure(font=("Segoe UI", 10))
        self.txt.tag_configure("ok", foreground=p["ok"])
        self.txt.tag_configure("err", foreground=p["err"])
        self.txt.tag_configure("skip", foreground=p["warn"])
        self.txt.tag_configure("head", font=("Consolas", 9, "bold"), foreground=p["text"])
        self.set_drop_hover(False)
        self.paint_ink()
        self.btn_theme.configure(
            text="☀  Mode terang" if self.theme_name == "dark" else "☾  Mode gelap")
        self.set_titlebar(self)

    def toggle_theme(self):
        self.theme_name = "light" if self.theme_name == "dark" else "dark"
        self.pal = PALETTES[self.theme_name]
        self.apply_theme()
        self.save_settings()

    def set_drop_hover(self, on):
        p = self.pal
        self.drop_zone.configure(
            bg=p["drop_hover"] if on else p["drop_bg"], fg=p["drop_fg"],
            highlightbackground=p["drop_border"], highlightcolor=p["drop_border"])

    def paint_ink(self):
        if self._ink_good is None:
            return
        self.lbl_ink.configure(
            text=self._ink_text,
            foreground=self.pal["ok"] if self._ink_good else self.pal["err"])

    # ---------- UI
    def make_card(self, parent, title=None):
        """Kartu putih/gelap berbingkai tipis. Return (kartu_luar, badan_untuk_isi)."""
        outer = self.reg(tk.Frame(parent, highlightthickness=1),
                         bg="card", highlightbackground="border", highlightcolor="border")
        inner = ttk.Frame(outer, style="Card.TFrame", padding=(14, 10, 14, 12))
        inner.pack(fill="both", expand=True)
        if title:
            ttk.Label(inner, text=title, style="CardTitle.TLabel").pack(anchor="w", pady=(0, 6))
        body = ttk.Frame(inner, style="Card.TFrame")
        body.pack(fill="both", expand=True)
        return outer, body

    def build_ui(self):
        pad = {"padx": 6, "pady": 4}
        side = 16
        try:
            ttk.Style(self).theme_use("clam")  # satu-satunya tema bawaan yang bisa diwarnai penuh
        except tk.TclError:
            pass

        # ===== header: judul, Bantuan, pengalih tema
        header = ttk.Frame(self, padding=(side, 14, side, 6))
        header.pack(fill="x")
        try:
            img = tk.PhotoImage(file=resource_path("icon.png"))
            self._hdr_img = img.subsample(2, 2)
            ttk.Label(header, image=self._hdr_img).pack(side="left", padx=(0, 10))
        except Exception:  # noqa: BLE001
            pass
        titles = ttk.Frame(header)
        titles.pack(side="left")
        ttk.Label(titles, text=APP_NAME, style="Title.TLabel").pack(anchor="w")
        ttk.Label(titles, text=f"Versi {APP_VERSION}  ·  Konversi massal SVG ke EPS",
                  style="Muted.TLabel").pack(anchor="w")
        right = ttk.Frame(header)
        right.pack(side="right")
        self.btn_theme = ttk.Button(right, command=self.toggle_theme)
        self.btn_theme.pack(side="right", padx=(6, 0))
        self.mb_help = ttk.Menubutton(right, text="Bantuan ▾")
        self.mb_help.pack(side="right")
        self.menu_help = self.reg(
            tk.Menu(self.mb_help, tearoff=0, bd=0, relief="flat", activeborderwidth=0),
            bg="card", fg="text", activebackground="accent", activeforeground="accent_fg")
        self.menu_help.add_command(label="Cara pakai", command=lambda: self.show_about(1))
        self.menu_help.add_command(label="Unduh Inkscape", command=self.download_inkscape)
        self.menu_help.add_command(label="Periksa pembaruan",
                                   command=lambda: self.check_update(True))
        if active_links(DONATE_LINKS) or active_links(SOCIAL_LINKS):
            self.menu_help.add_command(label="♥ Dukung & ikuti",
                                       command=lambda: self.show_about(3))
        self.menu_help.add_separator()
        self.menu_help.add_command(label="Tentang aplikasi", command=lambda: self.show_about(0))
        self.mb_help["menu"] = self.menu_help

        # ===== banner pembaruan (baru tampil bila ada versi lebih baru)
        self.banner = self.reg(tk.Frame(self, highlightthickness=1),
                               bg="drop_bg", highlightbackground="drop_border",
                               highlightcolor="drop_border")
        bin_ = ttk.Frame(self.banner, style="Banner.TFrame", padding=(12, 8))
        bin_.pack(fill="x")
        self.lbl_update = ttk.Label(bin_, text="", style="Banner.TLabel")
        self.lbl_update.pack(side="left")
        ttk.Button(bin_, text="Nanti", command=self.dismiss_update).pack(side="right")
        ttk.Button(bin_, text="⬇ Perbarui", style="Update.Accent.TButton",
                   command=self.do_update).pack(side="right", padx=(0, 6))

        # ===== zona drag & drop
        drop_text = ("⬇  Tarik & letakkan FOLDER SVG di sini\natau klik untuk memilih folder"
                     if HAS_DND else
                     "Klik untuk memilih folder SVG\n(drag & drop tidak aktif: pip install tkinterdnd2)")
        self.drop_zone = tk.Label(
            self, text=drop_text, font=("Segoe UI", 11, "bold"), justify="center",
            cursor="hand2", pady=14, bd=0, highlightthickness=2)
        self.drop_zone.pack(fill="x", padx=side, pady=(4, 8))
        self.drop_zone.bind("<Button-1>", lambda e: self.pick_in())
        self.drop_zone.bind("<Enter>", lambda e: self.set_drop_hover(True))
        self.drop_zone.bind("<Leave>", lambda e: self.set_drop_hover(False))

        # ===== kartu: folder & Inkscape
        c1, f = self.make_card(self, "Folder & Inkscape")
        c1.pack(fill="x", padx=side, pady=4)
        f.columnconfigure(1, weight=1)
        ttk.Label(f, text="Folder SVG", style="Card.TLabel").grid(row=0, column=0, sticky="w", **pad)
        self.ent_in = ttk.Entry(f, textvariable=self.var_in)
        self.ent_in.grid(row=0, column=1, sticky="ew", **pad)
        ttk.Button(f, text="Pilih...", command=self.pick_in).grid(row=0, column=2, **pad)

        ttk.Label(f, text="Folder EPS", style="Card.TLabel").grid(row=1, column=0, sticky="w", **pad)
        self.ent_out = ttk.Entry(f, textvariable=self.var_out)
        self.ent_out.grid(row=1, column=1, sticky="ew", **pad)
        ttk.Button(f, text="Pilih...", command=self.pick_out).grid(row=1, column=2, **pad)
        ttk.Label(f, text="Kosongkan = otomatis dibuat subfolder \"EPS\" di folder SVG",
                  style="CardMuted.TLabel").grid(row=2, column=1, sticky="w", padx=6)

        ttk.Label(f, text="Inkscape", style="Card.TLabel").grid(row=3, column=0, sticky="w", **pad)
        ttk.Entry(f, textvariable=self.var_ink).grid(row=3, column=1, sticky="ew", **pad)
        ttk.Button(f, text="Cari...", command=self.pick_ink).grid(row=3, column=2, **pad)
        ink_row = ttk.Frame(f, style="Card.TFrame")
        ink_row.grid(row=4, column=1, columnspan=2, sticky="w", padx=6, pady=(0, 2))
        self.lbl_ink = ttk.Label(ink_row, text="", style="Card.TLabel")
        self.lbl_ink.pack(side="left")
        self.btn_dl = ttk.Button(ink_row, text="⬇ Unduh Inkscape", command=self.download_inkscape)
        self.btn_recheck = ttk.Button(ink_row, text="Periksa ulang", command=self.check_inkscape)

        # ===== kartu: opsi
        c2, o = self.make_card(self, "Opsi konversi")
        c2.pack(fill="x", padx=side, pady=4)
        for i in range(3):
            o.columnconfigure(i, weight=1, uniform="opt")
        cb = "Card.TCheckbutton"
        ttk.Checkbutton(o, text="Sertakan subfolder", variable=self.var_sub,
                        style=cb).grid(row=0, column=0, sticky="w", **pad)
        ttk.Checkbutton(o, text="Timpa EPS yang sudah ada", variable=self.var_over,
                        style=cb).grid(row=0, column=1, sticky="w", **pad)
        ttk.Checkbutton(o, text="Teks jadi kurva (text to path)", variable=self.var_text,
                        style=cb).grid(row=0, column=2, sticky="w", **pad)

        ps = ttk.Frame(o, style="Card.TFrame")
        ps.grid(row=1, column=0, sticky="w", **pad)
        ttk.Label(ps, text="PostScript level", style="Card.TLabel").pack(side="left")
        self.cmb_ps = ttk.Combobox(ps, textvariable=self.var_ps, values=("2", "3"),
                                   width=4, state="readonly")
        self.cmb_ps.pack(side="left", padx=(8, 0))
        pj = ttk.Frame(o, style="Card.TFrame")
        pj.grid(row=1, column=1, sticky="w", **pad)
        ttk.Label(pj, text="Proses paralel", style="Card.TLabel").pack(side="left")
        ttk.Spinbox(pj, from_=1, to=8, textvariable=self.var_jobs, width=4).pack(
            side="left", padx=(8, 0))

        ttk.Separator(o).grid(row=2, column=0, columnspan=3, sticky="ew", pady=8)

        ttk.Checkbutton(o, text="Syarat Stock: otomatis ukuran 4–25 MP (Shutterstock)",
                        variable=self.var_stock, style=cb).grid(
            row=3, column=0, columnspan=2, sticky="w", **pad)
        tf = ttk.Frame(o, style="Card.TFrame")
        tf.grid(row=3, column=2, sticky="w", **pad)
        ttk.Label(tf, text="Target", style="Card.TLabel").pack(side="left")
        ttk.Spinbox(tf, from_=4.5, to=24, increment=0.5, textvariable=self.var_target,
                    width=5).pack(side="left", padx=6)
        ttk.Label(tf, text="MP", style="Card.TLabel").pack(side="left")
        ttk.Checkbutton(o, text="Pangkas kanvas ke ukuran gambar (disarankan)",
                        variable=self.var_crop, style=cb).grid(
            row=4, column=0, columnspan=2, sticky="w", **pad)
        ttk.Checkbutton(o, text="Mode Vecteezy: abaikan filter & periksa raster "
                                "(cegah error \"embedded raster objects\")",
                        variable=self.var_vecteezy, style=cb).grid(
            row=5, column=0, columnspan=3, sticky="w", **pad)

        # ===== tombol utama
        btns = ttk.Frame(self)
        btns.pack(fill="x", padx=side, pady=(10, 4))
        self.btn_start = ttk.Button(btns, text="▶  KONVERSI SEKARANG", style="Accent.TButton",
                                    command=self.start)
        self.btn_start.pack(side="left", fill="x", expand=True)
        self.btn_stop = ttk.Button(btns, text="Batal", style="Stop.TButton",
                                   command=self.stop, state="disabled")
        self.btn_stop.pack(side="left", padx=(8, 0))

        # ===== progress
        prog = ttk.Frame(self)
        prog.pack(fill="x", padx=side, pady=(4, 2))
        self.pbar = ttk.Progressbar(prog, mode="determinate", maximum=100)
        self.pbar.pack(fill="x")
        self.lbl_prog = ttk.Label(prog, text="Siap.", style="Muted.TLabel")
        self.lbl_prog.pack(anchor="w", pady=(4, 2))

        # ===== baris bawah (dipasang sebelum log agar tetap terlihat saat jendela dikecilkan)
        bottom = ttk.Frame(self, padding=(side, 4, side, 12))
        bottom.pack(side="bottom", fill="x")
        self.btn_open = ttk.Button(bottom, text="Buka folder hasil",
                                   command=self.open_out, state="disabled")
        self.btn_open.pack(side="left")
        self.btn_csv = ttk.Button(bottom, text="Simpan laporan CSV...",
                                  command=self.save_report, state="disabled")
        self.btn_csv.pack(side="left", padx=6)
        ttk.Button(bottom, text="Tentang", command=lambda: self.show_about(0)).pack(side="right")
        if active_links(DONATE_LINKS):
            ttk.Button(bottom, text="♥ Dukung", command=lambda: self.show_about(3)).pack(
                side="right", padx=6)

        # ===== kartu: log
        c3, lf = self.make_card(self, "Log & laporan")
        c3.pack(fill="both", expand=True, padx=side, pady=4)
        self.txt = self.reg(
            tk.Text(lf, height=8, wrap="none", state="disabled", font=("Consolas", 9),
                    relief="flat", bd=0, highlightthickness=0, padx=8, pady=6),
            bg="log_bg", fg="text", insertbackground="text",
            selectbackground="accent", selectforeground="accent_fg")
        sb = ttk.Scrollbar(lf, command=self.txt.yview)
        self.txt.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        self.txt.pack(side="left", fill="both", expand=True)

        self.apply_theme()

    # ---------- helpers
    def log(self, text, tag=None):
        self.txt.configure(state="normal")
        self.txt.insert("end", text + "\n", tag)
        self.txt.see("end")
        self.txt.configure(state="disabled")

    def check_inkscape(self, _event=None):
        p = self.var_ink.get()
        if not (p and os.path.isfile(p)):
            p = find_inkscape("")  # coba deteksi ulang (mis. setelah Inkscape diinstal)
            if p:
                self.var_ink.set(p)
        if p and os.path.isfile(p):
            v = inkscape_version(p)
            self._ink_good = True
            self._ink_text = f"✔ {v}" if v else "✔ Ditemukan"
            self.paint_ink()
            self.btn_dl.pack_forget()
            self.btn_recheck.pack_forget()
            return True
        self._ink_good = False
        self._ink_text = "✖ Inkscape belum terinstal."
        self.paint_ink()
        self.btn_dl.pack(side="left", padx=(8, 4))
        self.btn_recheck.pack(side="left")
        return False

    def inkscape_ok(self):
        p = self.var_ink.get().strip()
        return bool(p) and os.path.isfile(p)

    def download_inkscape(self):
        webbrowser.open(INKSCAPE_URL)
        messagebox.showinfo(
            APP_NAME,
            "Halaman unduhan Inkscape dibuka di browser.\n\n"
            "1. Pilih Windows, lalu unduh installer (versi 1.x).\n"
            "2. Instal Inkscape.\n"
            "3. Kembali ke aplikasi ini, lalu klik \"Periksa ulang\" "
            "(atau cukup klik jendela ini, akan terdeteksi otomatis).")

    # ---------- pembaruan
    def check_update(self, manual=False):
        if not update_enabled():
            if manual:
                messagebox.showinfo(
                    APP_NAME, "Alamat GitHub untuk pembaruan belum diisi.\n\n"
                              "Isi GITHUB_REPO di svg2eps_converter.py terlebih dahulu.")
            return

        def work():
            try:
                self.q.put(("update", manual, fetch_latest_release(GITHUB_REPO), ""))
            except Exception as e:  # noqa: BLE001
                self.q.put(("update", manual, None, str(e)))

        threading.Thread(target=work, daemon=True).start()

    def on_update_result(self, manual, info, err):
        if info is None:
            if manual:
                messagebox.showwarning(
                    APP_NAME, "Tidak bisa memeriksa pembaruan.\n\nPastikan internet aktif, "
                              "repositori GitHub bersifat publik, dan sudah ada minimal "
                              f"satu Release.\n\n{err}")
            return
        if parse_version(info["version"]) > parse_version(APP_VERSION):
            if not manual and info["version"] == self.skip_version:
                return
            self.show_update_banner(info)
        elif manual:
            messagebox.showinfo(APP_NAME, f"Anda sudah memakai versi terbaru (v{APP_VERSION}).")

    def show_update_banner(self, info):
        self._update_info = info
        text = f"Versi {info['version']} tersedia (Anda memakai {APP_VERSION})."
        first = info["notes"].splitlines()[0].strip() if info["notes"] else ""
        if first:
            text += f"  {first[:70]}"
        self.lbl_update.configure(text=text)
        if not self.banner.winfo_ismapped():
            self.banner.pack(fill="x", padx=16, pady=(0, 6), before=self.drop_zone)

    def do_update(self):
        if self._update_info:
            open_link(self._update_info["download"])

    def dismiss_update(self):
        if self._update_info:
            self.skip_version = self._update_info["version"]
            self.save_settings()
        self.banner.pack_forget()

    # ---------- dialog Tentang
    def show_about(self, tab=0):
        p = self.pal
        win = tk.Toplevel(self)
        win.configure(bg=p["bg"])
        win.title(f"Tentang - {APP_NAME}")
        win.transient(self)
        win.resizable(False, False)
        try:
            win.iconbitmap(resource_path("icon.ico"))
        except Exception:  # noqa: BLE001
            pass

        head = ttk.Frame(win, padding=(18, 16, 18, 6))
        head.pack(fill="x")
        try:
            self._about_img = tk.PhotoImage(file=resource_path("icon.png"))
            ttk.Label(head, image=self._about_img).pack(side="left", padx=(0, 12))
        except Exception:  # noqa: BLE001
            pass
        titles = ttk.Frame(head)
        titles.pack(side="left")
        ttk.Label(titles, text=APP_NAME, style="Title.TLabel").pack(anchor="w")
        ttk.Label(titles, text=f"Versi {APP_VERSION}", style="Muted.TLabel").pack(anchor="w")

        nb = ttk.Notebook(win)
        nb.pack(fill="both", expand=True, padx=18, pady=8)
        for title, body in (("Tentang", ABOUT_TEXT), ("Cara pakai", HELP_TEXT),
                            ("Lisensi", LICENSE_TEXT)):
            f = ttk.Frame(nb, style="Card.TFrame")
            t = tk.Text(f, width=66, height=17, wrap="word", relief="flat", bd=0,
                        highlightthickness=0, font=("Segoe UI", 10), padx=12, pady=10,
                        bg=p["card"], fg=p["text"], selectbackground=p["accent"],
                        selectforeground=p["accent_fg"])
            t.insert("1.0", body)
            t.configure(state="disabled")
            t.pack(fill="both", expand=True)
            nb.add(f, text=title)
        donate = active_links(DONATE_LINKS)
        social = active_links(SOCIAL_LINKS)
        if donate or social:
            f = ttk.Frame(nb, style="Card.TFrame")
            if donate:
                ttk.Label(f, text=DONATE_MESSAGE, wraplength=520, justify="left",
                          style="Card.TLabel").pack(anchor="w", padx=14, pady=(14, 8))
                row = ttk.Frame(f, style="Card.TFrame")
                row.pack(anchor="w", padx=14, pady=4)
                for label, url in donate:
                    ttk.Button(row, text=f"♥ {label}",
                               command=lambda u=url: open_link(u)).pack(side="left", padx=(0, 6))
            if social:
                ttk.Separator(f).pack(fill="x", padx=14, pady=12)
                ttk.Label(f, text="Ikuti & hubungi saya", style="CardTitle.TLabel").pack(
                    anchor="w", padx=14, pady=(0, 6))
                grid = ttk.Frame(f, style="Card.TFrame")
                grid.pack(anchor="w", padx=14)
                for i, (label, url) in enumerate(social):
                    ttk.Button(grid, text=label, width=14,
                               command=lambda u=url: open_link(u)).grid(
                        row=i // 4, column=i % 4, padx=(0, 6), pady=3, sticky="w")
            nb.add(f, text="Dukung & Ikuti")
        nb.select(min(tab, len(nb.tabs()) - 1))

        btns = ttk.Frame(win, padding=(18, 4, 18, 16))
        btns.pack(fill="x")
        if WEBSITE:
            ttk.Button(btns, text="Buka situs", command=lambda: webbrowser.open(WEBSITE)).pack(
                side="left")
        ttk.Button(btns, text="Halaman Inkscape",
                   command=lambda: webbrowser.open("https://inkscape.org")).pack(
            side="left", padx=(6, 0))
        ttk.Button(btns, text="Tutup", command=win.destroy).pack(side="right")

        win.bind("<Escape>", lambda e: win.destroy())
        win.update_idletasks()
        x = self.winfo_x() + (self.winfo_width() - win.winfo_width()) // 2
        y = self.winfo_y() + (self.winfo_height() - win.winfo_height()) // 2
        win.geometry(f"+{max(x, 0)}+{max(y, 0)}")
        self.set_titlebar(win)
        win.grab_set()

    # ---------- drag & drop
    def setup_dnd(self):
        if not HAS_DND:
            return
        for w in (self, self.drop_zone, self.ent_in):
            w.drop_target_register(DND_FILES)
            w.dnd_bind("<<Drop>>", self.on_drop_in)
            w.dnd_bind("<<DropEnter>>", lambda e: self.set_drop_hover(True))
            w.dnd_bind("<<DropLeave>>", lambda e: self.set_drop_hover(False))
        self.ent_out.drop_target_register(DND_FILES)
        self.ent_out.dnd_bind("<<Drop>>", self.on_drop_out)

    def _dropped_folder(self, event):
        """Ambil folder dari hasil drop (folder langsung, atau folder induk dari file)."""
        self.set_drop_hover(False)
        items = self.tk.splitlist(event.data)
        if not items:
            return ""
        path = items[0]
        return path if os.path.isdir(path) else os.path.dirname(path)

    def on_drop_in(self, event):
        folder = self._dropped_folder(event)
        if folder:
            self.var_in.set(os.path.normpath(folder))
            n = len([f for f in os.listdir(folder) if f.lower().endswith(".svg")])
            self.lbl_prog.configure(text=f"Folder dipilih: {n} file SVG ditemukan. "
                                         "Klik KONVERSI SEKARANG.")

    def on_drop_out(self, event):
        folder = self._dropped_folder(event)
        if folder:
            self.var_out.set(os.path.normpath(folder))

    def pick_in(self):
        d = filedialog.askdirectory(title="Pilih folder berisi SVG")
        if d:
            self.var_in.set(d)

    def pick_out(self):
        d = filedialog.askdirectory(title="Pilih folder tujuan EPS")
        if d:
            self.var_out.set(d)

    def pick_ink(self):
        f = filedialog.askopenfilename(
            title="Pilih inkscape.com / inkscape.exe",
            filetypes=[("Inkscape", "inkscape.com inkscape.exe"), ("Semua file", "*.*")])
        if f:
            self.var_ink.set(f)
            self.check_inkscape()

    def collect_files(self, root):
        files = []
        if self.var_sub.get():
            for dp, dn, fn in os.walk(root):
                # lewati folder output otomatis agar tidak ikut terproses
                dn[:] = [d for d in dn if os.path.join(dp, d) != self.out_root]
                files += [os.path.join(dp, f) for f in fn if f.lower().endswith(".svg")]
        else:
            files = [os.path.join(root, f) for f in os.listdir(root)
                     if f.lower().endswith(".svg") and os.path.isfile(os.path.join(root, f))]
        return sorted(files)

    # ---------- run
    def start(self):
        in_root = self.var_in.get().strip()
        ink = self.var_ink.get().strip()
        if not os.path.isdir(in_root):
            messagebox.showwarning(APP_NAME, "Pilih folder SVG terlebih dahulu.")
            return
        if not os.path.isfile(ink):
            if messagebox.askyesno(
                    APP_NAME, "Inkscape belum terinstal di PC ini.\n\n"
                              "Buka halaman unduhan Inkscape sekarang?"):
                self.download_inkscape()
            return

        self.out_root = self.var_out.get().strip() or os.path.join(in_root, "EPS")
        files = self.collect_files(in_root)
        if not files:
            messagebox.showinfo(APP_NAME, "Tidak ada file .svg di folder tersebut.")
            return

        self.save_settings()
        self.results.clear()
        self.total, self.done = len(files), 0
        self.stop_event.clear()
        self.pbar.configure(value=0)
        self.txt.configure(state="normal"); self.txt.delete("1.0", "end")
        self.txt.configure(state="disabled")
        self.log(f"Mulai: {self.total} file | Output: {self.out_root}", "head")
        if self.var_vecteezy.get():
            self.log("Mode Vecteezy aktif: filter diabaikan, hasil diperiksa dari objek raster.")
        self.set_running(True)

        opts = {"overwrite": self.var_over.get(), "text_to_path": self.var_text.get(),
                "ps_level": self.var_ps.get(),
                "stock": self.var_stock.get(), "area_drawing": self.var_crop.get(),
                "target_mp": float(self.var_target.get() or 6.0),
                "ignore_filters": self.var_vecteezy.get(),
                "check_raster": self.var_vecteezy.get()}
        jobs = max(1, min(8, int(self.var_jobs.get() or 1)))
        self.t_start = time.time()
        self.worker = threading.Thread(
            target=self.run_all, args=(ink, in_root, files, opts, jobs), daemon=True)
        self.worker.start()

    def run_all(self, ink, in_root, files, opts, jobs):
        if opts.get("ignore_filters") and not inkscape_supports(ink, "--export-ignore-filters"):
            opts["ignore_filters"] = False
            self.q.put(("note", "Inkscape ini tidak mengenal --export-ignore-filters (pakai "
                                "Inkscape 1.x terbaru). Filter TIDAK diabaikan, tetapi hasil "
                                "tetap diperiksa dari objek raster."))

        def task(src):
            rel = os.path.relpath(src, in_root)
            dst = os.path.join(self.out_root, os.path.splitext(rel)[0] + ".eps")
            status, msg, dt = convert_one(ink, src, dst, opts, self.stop_event)
            self.q.put(("item", rel, dst, status, msg, dt))

        with ThreadPoolExecutor(max_workers=jobs) as ex:
            list(ex.map(task, files))
        self.q.put(("done",))

    def poll_queue(self):
        try:
            while True:
                m = self.q.get_nowait()
                if m[0] == "item":
                    _, rel, dst, status, msg, dt = m
                    self.results.append((rel, dst, status, msg, round(dt, 2)))
                    self.done += 1
                    tag = {"BERHASIL": "ok", "GAGAL": "err"}.get(status, "skip")
                    extra = "" if status == "BERHASIL" else f" - {msg}"
                    self.log(f"[{status}] {rel}{extra}", tag)
                    self.pbar.configure(value=self.done * 100 / self.total)
                    self.lbl_prog.configure(
                        text=f"{self.done}/{self.total} file  "
                             f"({self.done * 100 // self.total}%)")
                elif m[0] == "note":
                    self.log(m[1], "skip")
                elif m[0] == "update":
                    self.on_update_result(m[1], m[2], m[3])
                elif m[0] == "done":
                    self.finish()
        except queue.Empty:
            pass
        self.after(100, self.poll_queue)

    def finish(self):
        ok = sum(1 for r in self.results if r[2] == "BERHASIL")
        fail = sum(1 for r in self.results if r[2] == "GAGAL")
        skip = sum(1 for r in self.results if r[2] in ("DILEWATI", "BATAL"))
        raster = sum(1 for r in self.results if r[2] == "RASTER")
        dur = time.time() - self.t_start
        self.log("-" * 60)
        self.log(f"SELESAI dalam {dur:.1f} detik", "head")
        self.log(f"  Berhasil : {ok}", "ok")
        self.log(f"  Gagal    : {fail}", "err" if fail else None)
        if raster:
            self.log(f"  Berisi raster: {raster} (akan ditolak Vecteezy, lihat log di atas)", "err")
        self.log(f"  Dilewati : {skip}", "skip" if skip else None)
        self.lbl_prog.configure(
            text=f"Selesai: {ok} berhasil, {fail} gagal, {skip} dilewati"
                 + (f", {raster} berisi raster" if raster else ""))
        self.set_running(False)
        self.btn_open.configure(state="normal")
        self.btn_csv.configure(state="normal")
        self.auto_report()
        messagebox.showinfo(
            APP_NAME,
            f"Konversi selesai ({dur:.1f} detik)\n\nBerhasil : {ok}\nGagal    : {fail}\n"
            f"Dilewati : {skip}\n"
            + (f"Berisi raster : {raster} (cek log)\n" if raster else "")
            + f"\nHasil: {self.out_root}")

    def auto_report(self):
        try:
            os.makedirs(self.out_root, exist_ok=True)
            name = datetime.now().strftime("laporan_konversi_%Y%m%d_%H%M%S.csv")
            self.write_csv(os.path.join(self.out_root, name))
            self.log(f"Laporan disimpan: {name}")
        except Exception:
            pass

    def write_csv(self, path):
        with open(path, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f)
            w.writerow(["File SVG", "File EPS", "Status", "Keterangan", "Durasi (detik)"])
            w.writerows(self.results)

    def save_report(self):
        p = filedialog.asksaveasfilename(defaultextension=".csv",
                                         filetypes=[("CSV", "*.csv")],
                                         initialfile="laporan_konversi.csv")
        if p:
            self.write_csv(p)

    def stop(self):
        self.stop_event.set()
        self.btn_stop.configure(state="disabled")
        self.log("Membatalkan... menunggu proses yang sedang berjalan selesai.", "skip")

    def set_running(self, running):
        self.btn_start.configure(state="disabled" if running else "normal")
        self.btn_stop.configure(state="normal" if running else "disabled")
        if running:
            self.btn_open.configure(state="disabled")
            self.btn_csv.configure(state="disabled")

    def open_out(self):
        if os.path.isdir(self.out_root):
            if os.name == "nt":
                os.startfile(self.out_root)  # noqa: S606
            else:
                subprocess.Popen(["xdg-open", self.out_root])

    def on_close(self):
        if self.worker and self.worker.is_alive():
            if not messagebox.askyesno(APP_NAME, "Konversi masih berjalan. Keluar?"):
                return
            self.stop_event.set()
        self.save_settings()
        self.destroy()


if __name__ == "__main__":
    App().mainloop()
