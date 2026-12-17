"""
Glyph (字形)  -  dibuat oleh Daniel
====================================
Berjalan di background. Blok teks Mandarin di aplikasi apa saja, lalu tekan
Ctrl+Shift+Z: muncul popup kecil berisi pinyin + nada, dikelompokkan per kosakata.
Klik sebuah kosakata untuk melihat arti Inggrisnya (kamus CC-CEDICT, offline).

- Esc langsung menutup popup (tanpa klik). Klik kanan di popup juga menutup.
- Memakai RegisterHotKey bawaan Windows: tidak ada hook keyboard, jadi tidak
  mengganggu Shift+scroll dan tidak bikin lag.
- Popup tanpa bingkai, tidak mencuri fokus sampai kamu mengkliknya. Bar tipis di
  atasnya bisa diseret untuk memindahkan popup; kata yang disorot kursor menyala.
- Popup tidak menutup sendiri selama kursor masih di atasnya.
- Ctrl+Shift+X: capture layar. Drag kotak di area berisi hanzi (gambar, video, game,
  PDF scan); teksnya dibaca OCR bawaan Windows lalu tampil di popup yang sama.
- Tombol "Kata" / "Kalimat" di popup: mode Kalimat memecah teks per kalimat; klik
  sebuah kalimat untuk terjemahan Inggris (offline, Argos Translate).
- Kalau ada yang error, jejaknya dicatat di pinyin_error.log (sefolder dengan file ini).
- Isi clipboard lamamu (kalau berupa teks) dikembalikan setelah pinyin muncul.
- Ikon di system tray (dekat jam): Jeda / Keluar.

Install:  jalankan Install_Glyph.bat (memasang semuanya ke lingkungan .venv terpisah).
          Cek masalah: Cek_Glyph.bat. Manual: pip install pypinyin jieba pystray pillow winocr argostranslate
Kamus:    diunduh otomatis saat pertama jalan (butuh internet, sekali saja).
          Kalau gagal, unduh manual cedict_ts.u8 dan taruh sefolder dengan file ini.
Terjemahan: model Mandarin->Inggris diunduh otomatis saat pertama kali klik kalimat
          (butuh internet, sekali saja, ukuran ratusan MB).
OCR:      butuh paket bahasa Mandarin di Windows (Settings > Time & language >
          Language > Chinese (Simplified) > fitur "Optical character recognition").
"""

import ctypes
import io
import os
import queue
import re
import sys

FROZEN = bool(getattr(sys, "frozen", False))  # True kalau berjalan sebagai Glyph.exe (PyInstaller)
if FROZEN:  # exe tanpa konsol: sys.stdout/stderr = None, sebagian pustaka (tqdm, dll.) bisa error
    for _name in ("stdout", "stderr"):
        if getattr(sys, _name) is None:
            setattr(sys, _name, open(os.devnull, "w", encoding="utf-8"))


def _startup_check():
    """Kalau ada komponen inti yang belum terpasang, tampilkan pesan yang jelas.
    (Tanpa ini, program berbasis pythonw mati diam-diam tanpa pesan apa pun.)"""
    if FROZEN:  # semua komponen sudah dibundel; yang rusak ketahuan lewat Glyph.exe --selftest
        return
    import importlib.util
    need = [("tkinter", "tkinter (bagian dari Python; pasang ulang Python dan sertakan tcl/tk)"),
            ("pypinyin", "pypinyin"), ("jieba", "jieba"),
            ("pystray", "pystray"), ("PIL", "pillow")]
    missing = [hint for mod, hint in need if importlib.util.find_spec(mod) is None]
    if not missing:
        return
    text = ("Glyph tidak bisa dimulai karena komponen ini belum terpasang:\n\n - "
            + "\n - ".join(missing)
            + "\n\nSolusi: jalankan Install_Glyph.bat (di folder Glyph)."
            + "\n\nPython yang dipakai:\n" + sys.executable)
    try:
        import ctypes as _ct
        _ct.windll.user32.MessageBoxW(0, text, "Glyph", 0x10)
    except Exception:
        print(text, file=sys.stderr)
    sys.exit(1)


_startup_check()

import threading
import time
import tkinter as tk
import unicodedata

from ctypes import wintypes

from pypinyin import Style, pinyin

# ------------------------------------------------------------------ pengaturan
HOTKEY = "ctrl+shift+z"    # tombol pemicu, contoh lain: "f8", "ctrl+alt+p"
AUTO_ON_COPY = False       # True = pinyin juga muncul otomatis setiap Ctrl+C
RESTORE_CLIPBOARD = True   # kembalikan isi clipboard lama setelah menangkap teks
AUTO_CLOSE_SECONDS = 30    # popup hilang sendiri (ditunda selama kursor di atasnya); 0 = sampai Esc
MAX_CHARS = 60             # batas panjang teks yang diproses
CHARS_PER_ROW = 12         # jumlah hanzi per baris di popup
MEANING_WRAP = 420         # lebar maksimal teks arti (piksel)
POLL_MS = 400              # seberapa sering clipboard dicek (hanya untuk AUTO_ON_COPY)

SNIP_HOTKEY = "ctrl+shift+x"  # capture layar + OCR untuk teks yang tidak bisa diblok; None = nonaktif
DEFAULT_MODE = "kata"      # "kata" atau "kalimat" (popup mengingat pilihan terakhirmu)
SENT_MAX_CHARS = 300       # batas panjang teks di mode kalimat
SENT_WRAP = 460            # lebar maksimal satu kalimat di popup (piksel)
OCR_LANGS = ["zh-Hans-CN", "zh-CN", "zh-Hans"]  # kode bahasa OCR Windows, dicoba berurutan
TRANSLATE_PRELOAD = False  # True = model terjemahan dimuat saat program mulai (lebih boros RAM)

THEME = "gelap"            # "gelap" atau "terang"
TONE_COLORS_ON = False     # True = pinyin diwarnai menurut nada (default: monokrom)
FADE_IN = True             # popup muncul memudar halus; False = langsung muncul
ROUND_CORNERS = True       # sudut membulat (Windows 11; di Windows 10 diabaikan)

THEMES = {
    "gelap": dict(
        BG="#1b1d23", FG="#f4f5f7", FG_DIM="#9aa0ab", BORDER="#3a3f4b",
        HOVER="#272b35", HILITE="#34415e", DANGER="#ff6b6b",
        TONES={1: "#ff7b7b", 2: "#ffb454", 3: "#7ee08a", 4: "#6cb6ff", 5: "#9aa0ab"},
    ),
    "terang": dict(
        BG="#ffffff", FG="#16181d", FG_DIM="#6b7280", BORDER="#d0d4dc",
        HOVER="#f0f2f6", HILITE="#d8e5ff", DANGER="#d63a3a",
        TONES={1: "#d92d2d", 2: "#d9730d", 3: "#2a9d3f", 4: "#1f6fd1", 5: "#6b7280"},
    ),
}
_T = THEMES.get(THEME, THEMES["gelap"])
BG, FG, FG_DIM, BORDER = _T["BG"], _T["FG"], _T["FG_DIM"], _T["BORDER"]
HOVER, HILITE, DANGER = _T["HOVER"], _T["HILITE"], _T["DANGER"]
TONE_COLORS = _T["TONES"]
HANZI_FONT = ("Microsoft YaHei UI", 18)
PINYIN_FONT = ("Segoe UI", 11)
MEANING_FONT = ("Segoe UI", 11)
UI_FONT = ("Segoe UI", 9)
# -----------------------------------------------------------------------------

# Mode skrip : semua berkas sefolder dengan Glyph.pyw.
# Mode exe   : log dan kamus unduhan ditulis di folder Glyph.exe (BASE_DIR); berkas bawaan
#              (kamus, logo) dibundel PyInstaller di folder _internal (RES_DIR).
if FROZEN:
    BASE_DIR = os.path.dirname(os.path.abspath(sys.executable))
    RES_DIR = getattr(sys, "_MEIPASS", BASE_DIR)
else:
    BASE_DIR = RES_DIR = os.path.dirname(os.path.abspath(__file__))


def find_res(name):
    """Cari berkas: folder exe dulu (jadi bisa ditimpa pengguna), lalu berkas bawaan."""
    for d in (BASE_DIR, RES_DIR):
        p = os.path.join(d, name)
        if os.path.exists(p):
            return p
    return os.path.join(BASE_DIR, name)  # belum ada: tempat berkas ditulis kalau diunduh


CEDICT_FILE = find_res("cedict_ts.u8")
CEDICT_URL = "https://www.mdbg.net/chinese/export/cedict/cedict_1_0_ts_utf-8_mdbg.zip"
LOG_FILE = os.path.join(BASE_DIR, "pinyin_error.log")
LOGO_FILE = find_res("glyph_logo.png")  # logo Glyph untuk ikon tray
APP_NAME = "Glyph"
AUTHOR = "Daniel"             # nama pembuat: tampil di menu tray, tooltip, dan jendela Tentang


def log_error(*exc_info):
    """Catat error ke pinyin_error.log (program tanpa konsol, jadi error tidak terlihat)."""
    try:
        import traceback
        try:  # log dibatasi ~512 KB; yang lama disimpan sebagai .old
            if os.path.getsize(LOG_FILE) > 512 * 1024:
                os.replace(LOG_FILE, LOG_FILE + ".old")
        except OSError:
            pass
        if exc_info:
            text = "".join(traceback.format_exception(*exc_info))
        else:
            text = traceback.format_exc()
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(time.strftime("%Y-%m-%d %H:%M:%S") + "\n" + text + "\n")
    except Exception:
        pass

HANZI = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff]")

_TONE_COMBINING = {"\u0304": 1, "\u0301": 2, "\u030c": 3, "\u0300": 4}


def tone_of(py):
    """Nomor nada (1-4) dari pinyin bertanda; 5 = netral / tanpa tanda."""
    for c in unicodedata.normalize("NFD", py):
        t = _TONE_COMBINING.get(c)
        if t:
            return t
    return 5


def pinyin_color(py):
    if TONE_COLORS_ON and py:
        return TONE_COLORS[tone_of(py)]
    return FG_DIM

try:  # supaya tulisan tajam di layar resolusi tinggi
    ctypes.windll.shcore.SetProcessDpiAwareness(1)
except Exception:
    pass

# ------------------------------------------------------------ Windows API
WM_HOTKEY = 0x0312
WM_APP = 0x8000
MOD_ALT, MOD_CONTROL, MOD_SHIFT, MOD_WIN, MOD_NOREPEAT = 0x1, 0x2, 0x4, 0x8, 0x4000
VK_ESC = 0x1B
KEYEVENTF_KEYUP = 0x0002
CF_TEXT, CF_UNICODETEXT, CF_HDROP = 1, 13, 15
ERROR_ALREADY_EXISTS = 183
_mutex = None


class KEYBDINPUT(ctypes.Structure):
    _fields_ = [
        ("wVk", wintypes.WORD), ("wScan", wintypes.WORD),
        ("dwFlags", wintypes.DWORD), ("time", wintypes.DWORD),
        ("dwExtraInfo", ctypes.c_size_t),
    ]


class MOUSEINPUT(ctypes.Structure):
    _fields_ = [
        ("dx", wintypes.LONG), ("dy", wintypes.LONG),
        ("mouseData", wintypes.DWORD), ("dwFlags", wintypes.DWORD),
        ("time", wintypes.DWORD), ("dwExtraInfo", ctypes.c_size_t),
    ]


class _INPUT_UNION(ctypes.Union):
    _fields_ = [("ki", KEYBDINPUT), ("mi", MOUSEINPUT)]


class INPUT(ctypes.Structure):
    _anonymous_ = ("u",)
    _fields_ = [("type", wintypes.DWORD), ("u", _INPUT_UNION)]


if hasattr(ctypes, "WinDLL"):
    user32 = ctypes.WinDLL("user32")
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    user32.RegisterHotKey.argtypes = [
        wintypes.HWND, ctypes.c_int, wintypes.UINT, wintypes.UINT]
    user32.UnregisterHotKey.argtypes = [wintypes.HWND, ctypes.c_int]
    user32.GetMessageW.argtypes = [
        ctypes.POINTER(wintypes.MSG), wintypes.HWND, wintypes.UINT, wintypes.UINT]
    user32.PeekMessageW.argtypes = [
        ctypes.POINTER(wintypes.MSG), wintypes.HWND, wintypes.UINT,
        wintypes.UINT, wintypes.UINT]
    user32.PostThreadMessageW.argtypes = [
        wintypes.DWORD, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]
    user32.PostQuitMessage.argtypes = [ctypes.c_int]
    user32.SendInput.argtypes = [
        wintypes.UINT, ctypes.POINTER(INPUT), ctypes.c_int]
    user32.GetAsyncKeyState.argtypes = [ctypes.c_int]
    user32.GetAsyncKeyState.restype = ctypes.c_short
    user32.IsClipboardFormatAvailable.argtypes = [wintypes.UINT]
    kernel32.CreateMutexW.argtypes = [ctypes.c_void_p, wintypes.BOOL, wintypes.LPCWSTR]
    kernel32.CreateMutexW.restype = wintypes.HANDLE
else:  # bukan Windows (hanya agar file bisa diimpor untuk pengujian)
    user32 = kernel32 = None


def clipboard_seq():
    """Nomor urut clipboard Windows; berubah setiap ada salinan baru."""
    try:
        return user32.GetClipboardSequenceNumber()
    except Exception:
        return None


def clipboard_has_text():
    """True hanya kalau clipboard benar-benar berisi teks (bukan file/gambar)."""
    try:
        return bool(user32.IsClipboardFormatAvailable(CF_UNICODETEXT)
                    or user32.IsClipboardFormatAvailable(CF_TEXT))
    except Exception:
        return True


def clipboard_has_files():
    """True kalau clipboard berisi file yang disalin (mis. dari File Explorer)."""
    try:
        return bool(user32.IsClipboardFormatAvailable(CF_HDROP))
    except Exception:
        return False


def already_running():
    """Cegah program dijalankan dua kali (instance kedua tidak kebagian hotkey)."""
    global _mutex
    if kernel32 is None:
        return False
    _mutex = kernel32.CreateMutexW(None, False, "Local\\PinyinHotkey_single_instance")
    return ctypes.get_last_error() == ERROR_ALREADY_EXISTS


def send_ctrl_c():
    """Kirim Ctrl+C ke aplikasi yang sedang aktif."""
    events = []
    for vk, flags in ((0x11, 0), (0x43, 0), (0x43, KEYEVENTF_KEYUP), (0x11, KEYEVENTF_KEYUP)):
        i = INPUT()
        i.type = 1  # INPUT_KEYBOARD
        i.ki = KEYBDINPUT(vk, 0, flags, 0, 0)
        events.append(i)
    arr = (INPUT * len(events))(*events)
    user32.SendInput(len(events), arr, ctypes.sizeof(INPUT))


def modifiers_down():
    return any(user32.GetAsyncKeyState(vk) & 0x8000 for vk in (0x10, 0x11, 0x12, 0x5B, 0x5C))


def parse_hotkey(spec):
    """'ctrl+shift+z' -> (modifier, virtual-key)."""
    mods, vk = 0, None
    for part in spec.lower().replace(" ", "").split("+"):
        if part in ("ctrl", "control"):
            mods |= MOD_CONTROL
        elif part == "shift":
            mods |= MOD_SHIFT
        elif part == "alt":
            mods |= MOD_ALT
        elif part in ("win", "windows"):
            mods |= MOD_WIN
        elif part in ("esc", "escape"):
            vk = VK_ESC
        elif re.fullmatch(r"f([1-9]|1[0-9]|2[0-4])", part):
            vk = 0x70 + int(part[1:]) - 1
        elif len(part) == 1 and part.isalnum():
            vk = ord(part.upper())
        else:
            raise ValueError(f"Tombol tidak dikenal: {part}")
    if vk is None:
        raise ValueError("Hotkey harus punya satu tombol utama")
    return mods, vk


class HotkeyThread(threading.Thread):
    """Thread dengan message loop sendiri untuk RegisterHotKey (tanpa hook)."""

    def __init__(self, on_trigger):
        super().__init__(daemon=True)
        self.on_trigger = on_trigger
        self.cmds = queue.Queue()
        self.ready = threading.Event()
        self.tid = None
        self.ids = {}      # nama -> id
        self.names = {}    # id -> nama
        self.name_ids = {}  # nama -> id tetap (dipakai ulang)
        self.result = {}   # nama -> berhasil terdaftar?
        self.next_id = 1

    def run(self):
        self.tid = kernel32.GetCurrentThreadId()
        msg = wintypes.MSG()
        user32.PeekMessageW(ctypes.byref(msg), None, 0, 0, 0)  # buat antrean pesan
        self.ready.set()
        while user32.GetMessageW(ctypes.byref(msg), None, 0, 0) > 0:
            if msg.message == WM_HOTKEY:
                name = self.names.get(msg.wParam)
                if name:
                    try:
                        self.on_trigger(name)
                    except Exception:
                        pass
            elif msg.message == WM_APP:
                self._process()

    def request(self, cmd):
        self.cmds.put(cmd)
        if self.tid:
            user32.PostThreadMessageW(self.tid, WM_APP, 0, 0)

    def _unregister(self, name):
        hid = self.ids.pop(name, None)
        if hid is not None:
            user32.UnregisterHotKey(None, hid)
            self.names.pop(hid, None)

    def _process(self):
        while True:
            try:
                cmd = self.cmds.get_nowait()
            except queue.Empty:
                return
            if cmd[0] == "add":
                _, name, mods, vk, done = cmd
                self._unregister(name)
                hid = self.name_ids.get(name)
                if hid is None:
                    hid = self.next_id
                    self.next_id += 1
                    self.name_ids[name] = hid
                ok = bool(user32.RegisterHotKey(None, hid, mods | MOD_NOREPEAT, vk))
                if ok:
                    self.ids[name] = hid
                    self.names[hid] = name
                self.result[name] = ok
                if done:
                    done.set()
            elif cmd[0] == "remove":
                self._unregister(cmd[1])
            elif cmd[0] == "quit":
                for name in list(self.ids):
                    self._unregister(name)
                user32.PostQuitMessage(0)


# ------------------------------------------------------ pinyin & kosakata
_jieba = None


def get_jieba():
    global _jieba
    if _jieba is None:
        try:
            import jieba
            jieba.setLogLevel(60)
            _jieba = jieba
        except Exception:
            _jieba = False
    return _jieba


def split_words(text):
    """Pecah teks jadi kosakata. Tanpa jieba, jatuh ke per-karakter."""
    j = get_jieba()
    if j:
        tokens = list(j.cut(text))
        if "".join(tokens) == text:
            return tokens
    return list(text)


def get_pinyin(text):
    """Mengembalikan daftar (karakter, pinyin_bertanda), satu per karakter."""
    split = lambda s: list(s)  # karakter non-hanzi dipecah satu-satu
    marks = pinyin(text, style=Style.TONE, errors=split)
    if len(marks) != len(text):
        marks = [
            pinyin(c, style=Style.TONE, errors=split)[0] if HANZI.match(c) else [""]
            for c in text
        ]
    return [(ch, m[0] if HANZI.match(ch) else "") for ch, m in zip(text, marks)]


def build_words(text):
    """Daftar (kosakata, [(karakter, pinyin), ...])."""
    chars = get_pinyin(text)
    words, pos = [], 0
    for tok in split_words(text):
        words.append((tok, chars[pos:pos + len(tok)]))
        pos += len(tok)
    return words


_SENT = re.compile(
    r"[^。！？!?；;\n]*[。！？!?；;]+[”’」』）)\"']*|[^。！？!?；;\n]+")
_CJK = "\u3000-\u303f\u3400-\u4dbf\u4e00-\u9fff\uff00-\uffef"


def split_sentences(text):
    """Pecah teks Mandarin jadi kalimat (berdasarkan 。！？； dan baris baru)."""
    sents = [m.group().strip() for m in _SENT.finditer(text)]
    return [x for x in sents if HANZI.search(x)]


def pinyin_line(words):
    """Satu baris pinyin untuk satu kalimat, dikelompokkan per kosakata."""
    out = ""
    for tok, seg in words:
        if not tok.strip():
            continue
        if HANZI.search(tok):
            piece = "".join(py or ch for ch, py in seg)
            out += (" " if out and not out.endswith(" ") else "") + piece
        else:
            out += tok
    return out


def tidy_ocr(text):
    """Rapikan hasil OCR: buang spasi antar-hanzi, sambung baris yang terpotong
    di tengah kalimat."""
    text = re.sub(rf"[ \t]+(?=[{_CJK}])|(?<=[{_CJK}])[ \t]+", "", text)
    out = ""
    for line in (ln.strip() for ln in text.splitlines()):
        if not line:
            continue
        if out and out[-1] not in "。！？!?；;”’」』":
            out += line
        else:
            out += ("\n" if out else "") + line
    return out


_ocr_tag = None


def ocr_image(img):
    """Baca teks Mandarin dari gambar PIL lewat OCR bawaan Windows (paket winocr).
    Mengembalikan (teks, pesan_error); salah satunya None."""
    try:
        import winocr
    except ImportError:
        return None, "OCR belum terpasang: jalankan  pip install winocr"
    try:
        from PIL import Image
        if max(img.size) <= 1800:  # teks kecil lebih mudah terbaca kalau diperbesar
            resample = getattr(Image, "Resampling", Image).LANCZOS
            img = img.resize((img.width * 2, img.height * 2), resample)
    except Exception:
        pass
    global _ocr_tag
    tags = ([_ocr_tag] if _ocr_tag else []) + [t for t in OCR_LANGS if t != _ocr_tag]
    last_exc = None
    for tag in tags:
        try:
            res = winocr.recognize_pil_sync(img, tag)
            text = res["text"] if isinstance(res, dict) else res.text
            _ocr_tag = tag  # lain kali langsung pakai kode ini
            return text, None
        except Exception:
            last_exc = sys.exc_info()
    if last_exc:
        log_error(*last_exc)
    return None, ("OCR gagal. Pastikan paket bahasa Mandarin (termasuk fitur OCR) "
                  "terpasang di Windows.")


def numbered_to_marks(pin):
    """'ni3 hao3' -> 'nǐ hǎo' (pinyin angka CC-CEDICT -> pinyin bertanda)."""
    try:
        from pypinyin.contrib.tone_convert import to_tone
    except Exception:
        return pin
    out = []
    for syl in pin.split():
        s = syl.replace("u:", "v").replace("U:", "V")
        try:
            r = to_tone(s)
            out.append(r[:-1] if r.endswith("5") else r)
        except Exception:
            out.append(syl)
    return " ".join(out)


def clean_defs(defs):
    out = [d for d in defs if not d.startswith("CL:")]
    return out or defs


def format_meaning(pieces, word):
    lines = []
    single = len(pieces) == 1 and pieces[0][0] == word
    for piece, entries in pieces:
        for pin, defs in entries[:2]:
            if isinstance(defs, str):
                defs = [d for d in defs.split("/") if d]
            body = "; ".join(clean_defs(defs)[:4])
            head = "" if single else piece + "  "
            lines.append(f"{head}{numbered_to_marks(pin)}  —  {body}")
    return "\n".join(lines[:4])


class Dictionary:
    """Kamus CC-CEDICT (Mandarin -> Inggris), dimuat di background."""

    def __init__(self):
        self.entries = {}
        self.state = "loading"  # loading | ready | missing

    def start(self):
        threading.Thread(target=self._load, daemon=True).start()

    def _load(self):
        if not os.path.exists(CEDICT_FILE):
            self._download()
        if not os.path.exists(CEDICT_FILE):
            self.state = "missing"
            return
        try:
            with open(CEDICT_FILE, encoding="utf-8") as f:
                self.parse_lines(f)
            self.state = "ready"
        except Exception:
            self.state = "missing"

    def _download(self):
        try:
            import urllib.request
            import zipfile
            data = urllib.request.urlopen(CEDICT_URL, timeout=30).read()
            with zipfile.ZipFile(io.BytesIO(data)) as z:
                name = next(n for n in z.namelist() if n.endswith(".u8"))
                with z.open(name) as src, open(CEDICT_FILE, "wb") as dst:
                    dst.write(src.read())
        except Exception:
            pass

    def parse_lines(self, lines):
        """Format baris: 'trad simp [pin yin] /arti1/arti2/'. Definisi disimpan
        mentah (satu string) dan baru dipecah saat arti ditampilkan: jauh lebih
        hemat memori dan waktu daripada membuat daftar string untuk ~200 ribu kata."""
        entries = self.entries
        intern = sys.intern
        for line in lines:
            if line[:1] == "#":
                continue
            parts = line.split(" ", 2)
            if len(parts) != 3:
                continue
            trad, simp, rest = parts
            b = rest.find("] /")
            if not rest.startswith("[") or b < 0:
                continue
            raw = rest[b + 3:].rstrip()
            if not raw.endswith("/"):
                continue
            item = (intern(rest[1:b]), raw[:-1])
            if simp in entries:
                entries[simp].append(item)
            else:
                entries[simp] = [item]
            if trad != simp:
                if trad in entries:
                    entries[trad].append(item)
                else:
                    entries[trad] = [item]

    def lookup(self, word):
        """Cari kata utuh; kalau tidak ada, pecah ke potongan terpanjang yang ada."""
        if word in self.entries:
            return [(word, self.entries[word])]
        out, i, n = [], 0, len(word)
        while i < n:
            for j in range(n, i, -1):
                piece = word[i:j]
                if piece in self.entries:
                    out.append((piece, self.entries[piece]))
                    i = j
                    break
            else:
                i += 1
        return out

    def meaning(self, word):
        if self.state == "loading":
            return "Kamus sedang dimuat… klik lagi sebentar lagi."
        if self.state == "missing":
            return ("Kamus belum ada. Taruh cedict_ts.u8 di folder yang sama "
                    "dengan program ini, lalu jalankan ulang.")
        pieces = self.lookup(word)
        if not pieces:
            return "(arti tidak ditemukan)"
        return format_meaning(pieces, word)


# ------------------------------------------------------------------- aplikasi
class Translator:
    """Terjemahan Mandarin -> Inggris offline (Argos Translate).
    Dimuat saat pertama dipakai supaya program tetap ringan."""

    def __init__(self):
        self.model = None
        self.state = "idle"        # idle | ready | nolib | badlib | missing
        self.import_error = ""     # isi error asli kalau Argos terpasang tapi gagal dimuat
        self.lock = threading.Lock()

    def preload(self):
        threading.Thread(target=self._ensure, daemon=True).start()

    def _ensure(self):
        with self.lock:
            if self.state == "ready":
                return
            try:
                import importlib
                importlib.invalidate_caches()  # supaya paket yang baru dipasang terbaca
                import argostranslate.package as pkg
                import argostranslate.translate as tr
            except Exception as e:
                # "belum terpasang" hanya kalau argostranslate sendiri yang tidak ada.
                # Selain itu (dependensi hilang, DLL gagal, Python tidak cocok) error aslinya dicatat.
                if isinstance(e, ModuleNotFoundError) and (e.name or "").split(".")[0] == "argostranslate":
                    self.state = "nolib"
                else:
                    self.state = "badlib"
                    self.import_error = f"{type(e).__name__}: {e}"
                    log_error()
                return
            try:
                self.model = self._find(tr)
                if self.model is None:  # model belum ada: unduh sekali
                    pkg.update_package_index()
                    cand = next((p for p in pkg.get_available_packages()
                                 if p.from_code == "zh" and p.to_code == "en"), None)
                    if cand is not None:
                        pkg.install_from_path(cand.download())
                        self.model = self._find(tr)
            except Exception:
                log_error()
                self.model = None
            self.state = "ready" if self.model else "missing"

    @staticmethod
    def _find(tr):
        langs = tr.get_installed_languages()
        src = next((x for x in langs if x.code == "zh"), None)
        dst = next((x for x in langs if x.code == "en"), None)
        return src.get_translation(dst) if src and dst else None

    def translate(self, text):
        """Mengembalikan (terjemahan, pesan_error); salah satunya None."""
        self._ensure()
        if self.state == "nolib" and FROZEN:
            return None, ("Modul terjemahan tidak ikut terbungkus saat Glyph.exe dibuat.\n"
                          "Build ulang dengan build_exe.bat, lalu jalankan  Glyph.exe --selftest")
        if self.state == "nolib":
            exe = sys.executable
            py = (os.path.join(os.path.dirname(exe), "python.exe")
                  if exe.lower().endswith("pythonw.exe") else exe)
            return None, ("Argos tidak ditemukan di Python yang menjalankan program ini:\n"
                          + exe + "\nPasang untuk Python itu:\n"
                          + '"' + py + '" -m pip install argostranslate')
        if self.state == "badlib":
            hint = ""
            if "DLL load failed" in self.import_error:
                hint = ("\n\nKemungkinan: (1) Visual C++ Redistributable (x64) belum terpasang: pasang lalu "
                        "RESTART komputer\nhttps://aka.ms/vs/17/release/vc_redist.x64.exe\n"
                        "(2) isi folder _internal tidak lengkap: ekstrak ulang zip, atau build ulang.\n"
                        "Jalankan  Glyph.exe --selftest  untuk melihat bagian mana yang rusak.")
            return None, ("Argos terpasang tetapi gagal dimuat:\n" + self.import_error + hint
                          + "\n(detail lengkap ada di pinyin_error.log)")
        if self.model is None:
            return None, ("Model Mandarin-Inggris belum ada dan gagal diunduh. "
                          "Cek internet, lalu klik kalimatnya lagi.")
        try:
            with self.lock:
                out = self.model.translate(text)
        except Exception as e:
            log_error()
            return None, f"Terjemahan gagal: {e}"
        return out.strip(), None


class App:
    def __init__(self):
        self.root = tk.Tk()
        self.root.withdraw()
        self.root.report_callback_exception = log_error
        self.dictionary = Dictionary()
        self.dictionary.start()
        self.translator = Translator()
        if TRANSLATE_PRELOAD:
            self.translator.preload()
        threading.Thread(target=self._warm_up, daemon=True).start()
        self.popup = None
        self.inner = None
        self.meaning_title = None
        self.meaning_lbl = None
        self.selected = None
        self.close_job = None
        self.paused = False
        self.quit = False
        self.auto = AUTO_ON_COPY
        self.hk = None                 # HotkeyThread, diisi oleh start_hotkey
        self.hk_mods = self.hk_vk = None
        self.jobs = queue.Queue()      # perintah dari thread tombol ke Tk
        self.mode = DEFAULT_MODE if DEFAULT_MODE in ("kata", "kalimat") else "kata"
        self.cur_text = ""
        self.pending = {}              # id terjemahan -> label yang menunggu hasil
        self.trans_cache = {}
        self.next_id = 0
        self.snipping = False
        self.snip_win = None
        self.snip_mods = self.snip_vk = None
        self.capturing = False
        self.last_text = self.read_clip() or ""
        self.last_seq = clipboard_seq()
        self.tick()
        self.check_jobs()

    @staticmethod
    def _warm_up():
        j = get_jieba()
        if j:
            j.initialize()

    # ------------------------------------------------------------ clipboard
    def read_clip(self):
        if user32 is not None and not clipboard_has_text():
            return None  # isinya file/gambar: jangan dibaca sebagai teks
        try:
            return self.root.clipboard_get()
        except tk.TclError:
            return None  # clipboard kosong, sedang dikunci, atau bukan teks

    def tick(self):
        """Pemantau clipboard (hanya bereaksi kalau mode otomatis aktif)."""
        if self.quit:
            if self.hk:
                self.hk.request(("quit",))
            self.root.destroy()
            return
        if self.auto and not self.capturing:
            text = self.read_clip()
            if text is not None:
                seq = clipboard_seq()
                changed = text != self.last_text or (
                    seq is not None and seq != self.last_seq
                )
                if changed:
                    self.last_text, self.last_seq = text, seq
                    if self.auto and not self.paused and HANZI.search(text):
                        self.show(text)
        self.root.after(POLL_MS, self.tick)

    def set_paused(self, value):
        self.paused = value
        if self.hk and self.hk_vk is not None:
            if value:  # saat dijeda, tombol dilepas supaya berfungsi normal lagi
                self.hk.request(("remove", "main"))
                self.hk.request(("remove", "snip"))
            else:
                self.hk.request(("add", "main", self.hk_mods, self.hk_vk, None))
                if self.snip_vk is not None:
                    self.hk.request(("add", "snip", self.snip_mods, self.snip_vk, None))

    # ------------------------------------------------- tangkap lewat hotkey
    def check_jobs(self):
        try:
            while True:
                job = self.jobs.get_nowait()
                try:
                    if job == "capture":
                        self.begin_capture()
                    elif job == "snip":
                        self.begin_snip()
                    elif job == "close":
                        self.cancel_snip()
                        self.close_popup()
                    elif isinstance(job, tuple):
                        self.on_job(job)
                except Exception:
                    log_error()
        except queue.Empty:
            pass
        self.root.after(50, self.check_jobs)

    def on_job(self, job):
        """Hasil dari thread latar (OCR, terjemahan) yang harus ditampilkan di Tk."""
        if job[0] == "ocr":
            self.finish_ocr(job[1], job[2])
        elif job[0] == "trans":
            self.finish_translation(job[1], job[2], job[3], job[4])

    # ------------------------------------------------- capture layar + OCR
    def begin_snip(self):
        """Layar diredupkan; drag sebuah kotak di area yang berisi hanzi."""
        if self.paused or self.snipping or self.capturing:
            return
        self.close_popup()
        self.snipping = True
        self._arm_esc()
        if user32 is not None:  # seluruh layar, termasuk monitor kedua
            x0, y0 = user32.GetSystemMetrics(76), user32.GetSystemMetrics(77)
            w, h = user32.GetSystemMetrics(78), user32.GetSystemMetrics(79)
        else:
            x0 = y0 = 0
            w, h = self.root.winfo_screenwidth(), self.root.winfo_screenheight()
        ov = tk.Toplevel(self.root)
        self.snip_win = ov
        ov.overrideredirect(True)
        ov.attributes("-topmost", True)
        ov.attributes("-alpha", 0.3)
        ov.configure(bg="black")
        ov.geometry(f"{w}x{h}+{x0}+{y0}")
        cv = tk.Canvas(ov, bg="black", highlightthickness=0, cursor="crosshair")
        cv.pack(fill="both", expand=True)
        st = {"rx": 0, "ry": 0, "cx": 0, "cy": 0, "rect": None}

        def press(e):
            st["rx"], st["ry"], st["cx"], st["cy"] = e.x_root, e.y_root, e.x, e.y
            st["rect"] = cv.create_rectangle(
                e.x, e.y, e.x, e.y, outline="#00e5ff", width=2)

        def drag(e):
            if st["rect"] is not None:
                cv.coords(st["rect"], st["cx"], st["cy"], e.x, e.y)

        def release(e):
            if st["rect"] is None:
                return
            box = (min(st["rx"], e.x_root), min(st["ry"], e.y_root),
                   max(st["rx"], e.x_root), max(st["ry"], e.y_root))
            self._end_snip()
            if box[2] - box[0] < 8 or box[3] - box[1] < 8:
                self.show_message("Area terlalu kecil")
                return
            # beri waktu layar menggambar ulang tanpa lapisan redup sebelum difoto
            self.root.after(150, lambda: self._grab_and_ocr(box))

        cv.bind("<ButtonPress-1>", press)
        cv.bind("<B1-Motion>", drag)
        cv.bind("<ButtonRelease-1>", release)
        cv.bind("<Button-3>", lambda e: self.cancel_snip())
        ov.bind("<Escape>", lambda e: self.cancel_snip())
        ov.focus_force()

    def _end_snip(self):
        self.snipping = False
        if self.snip_win is not None:
            try:
                self.snip_win.destroy()
            except tk.TclError:
                pass
            self.snip_win = None
        self._disarm_esc()

    def cancel_snip(self):
        if self.snipping:
            self._end_snip()

    def _grab_and_ocr(self, box):
        try:
            from PIL import ImageGrab
            img = ImageGrab.grab(bbox=box, all_screens=True)
        except Exception:
            log_error()
            self.show_message("Gagal mengambil gambar layar (pillow terpasang?)", 4)
            return
        self.show_message("Membaca teks dari gambar…", 10)

        def work():
            try:
                text, err = ocr_image(img)
            except Exception as e:
                log_error()
                text, err = None, f"OCR gagal: {e}"
            self.jobs.put(("ocr", text, err))

        threading.Thread(target=work, daemon=True).start()

    def finish_ocr(self, text, err):
        if err:
            self.show_message(err, 6)
            return
        text = tidy_ocr(text or "")
        if HANZI.search(text):
            self.show(text)
        else:
            self.show_message("Tidak ada hanzi terbaca di area itu", 3)

    def begin_capture(self):
        if self.paused or self.capturing or not self.hk:
            return
        self.capturing = True
        self.saved_text = self.read_clip()
        self.before_text = self.saved_text
        self.before_seq = clipboard_seq()
        send_ctrl_c()  # salin teks yang sedang diblok
        self.root.after(30, lambda: self.finish_capture(0))

    def finish_capture(self, tries):
        text = self.read_clip()
        seq = clipboard_seq()
        if seq is not None:
            changed = seq != self.before_seq
        else:
            changed = text != self.before_text
        files = changed and clipboard_has_files()
        if (not changed or text is None) and not files and tries < 18:
            self.root.after(30, lambda: self.finish_capture(tries + 1))
            return

        if files:
            self.show_message("Yang terpilih file, bukan teks")
        elif changed and text and text.strip():
            if HANZI.search(text):
                self.show(text)
            else:
                self.show_message("Tidak ada hanzi di teks yang diblok")
        else:
            self.show_message("Tidak ada teks yang diblok")

        # kembalikan clipboard lama kapan pun Ctrl+C kita menimpanya
        if (
            changed
            and RESTORE_CLIPBOARD
            and self.saved_text is not None
            and self.saved_text != text
        ):
            try:
                self.root.clipboard_clear()
                self.root.clipboard_append(self.saved_text)
            except tk.TclError:
                pass

        self.last_text = self.read_clip() or ""
        self.last_seq = clipboard_seq()
        self.capturing = False

    # ----------------------------------------------------------- Esc global
    def _arm_esc(self):
        """Selama popup tampil, Esc di mana saja langsung menutupnya."""
        if self.hk:
            self.hk.request(("add", "esc", 0, VK_ESC, None))

    def _disarm_esc(self):
        if self.hk:
            self.hk.request(("remove", "esc"))

    # --------------------------------------------------------------- popup
    def close_popup(self):
        if self.close_job:
            self.root.after_cancel(self.close_job)
            self.close_job = None
        self._disarm_esc()
        if self.popup is not None:
            try:
                self.popup.destroy()
            except tk.TclError:
                pass
            self.popup = None
        self.inner = self.meaning_title = self.meaning_lbl = self.selected = None
        self.pending = {}

    def _new_window(self):
        self.close_popup()
        win = tk.Toplevel(self.root)
        win.withdraw()                      # disembunyikan dulu, tampil setelah siap
        self.popup = win
        win.overrideredirect(True)          # tanpa bingkai
        win.attributes("-topmost", True)
        win.configure(bg=BORDER)
        win.bind("<Button-3>", lambda e: self.close_popup())  # klik kanan = tutup
        inner = tk.Frame(win, bg=BG, padx=12, pady=8)
        inner.pack(padx=1, pady=1)
        self.inner = inner
        return win, inner

    def _restart_close_timer(self):
        if self.close_job:
            self.root.after_cancel(self.close_job)
            self.close_job = None
        if AUTO_CLOSE_SECONDS and self.popup is not None:
            self.close_job = self.root.after(
                AUTO_CLOSE_SECONDS * 1000, self._auto_close
            )

    def _pointer_in(self, w):
        """True kalau kursor mouse sedang berada di atas widget w."""
        try:
            x, y = self.root.winfo_pointerxy()
            return (w.winfo_rootx() <= x < w.winfo_rootx() + w.winfo_width()
                    and w.winfo_rooty() <= y < w.winfo_rooty() + w.winfo_height())
        except tk.TclError:
            return False

    def _auto_close(self):
        """Tutup otomatis, kecuali kursor masih di atas popup (sedang dibaca)."""
        self.close_job = None
        if self.popup is None:
            return
        if self._pointer_in(self.popup):
            self.close_job = self.root.after(2000, self._auto_close)
        else:
            self.close_popup()

    def _clamp(self, win, x, y):
        win.update_idletasks()
        w, h = win.winfo_reqwidth(), win.winfo_reqheight()
        x = max(0, min(x, win.winfo_screenwidth() - w - 10))
        y = max(0, min(y, win.winfo_screenheight() - h - 60))
        win.geometry(f"+{x}+{y}")

    def _round_corners(self, win):
        if not ROUND_CORNERS or user32 is None:
            return
        try:
            user32.GetParent.argtypes = [wintypes.HWND]
            user32.GetParent.restype = wintypes.HWND
            hwnd = user32.GetParent(win.winfo_id()) or win.winfo_id()
            dwm = ctypes.WinDLL("dwmapi")
            dwm.DwmSetWindowAttribute.argtypes = [
                wintypes.HWND, wintypes.DWORD, ctypes.c_void_p, wintypes.DWORD]
            pref = ctypes.c_int(2)  # DWMWCP_ROUND
            dwm.DwmSetWindowAttribute(hwnd, 33, ctypes.byref(pref), ctypes.sizeof(pref))
        except Exception:
            pass

    def _fade(self, win, alpha):
        if win is not self.popup:
            return
        alpha = min(1.0, alpha + 0.25)
        try:
            win.attributes("-alpha", alpha)
        except tk.TclError:
            return
        if alpha < 1.0:
            self.root.after(15, lambda: self._fade(win, alpha))

    def _reveal(self, win, fade=True):
        """Tampilkan popup yang sudah jadi (memudar halus, sudut membulat)."""
        fade = fade and FADE_IN
        try:
            if fade:
                win.attributes("-alpha", 0.0)
            win.deiconify()
            win.update_idletasks()
            self._round_corners(win)
            if fade:
                self._fade(win, 0.0)
        except tk.TclError:
            pass

    def _place_and_autoclose(self, win, seconds=None, at=None, fade=True):
        if at is None:  # taruh dekat kursor mouse, tetap di dalam layar
            at = (self.root.winfo_pointerx() + 14, self.root.winfo_pointery() + 14)
        self._clamp(win, at[0], at[1])
        self._reveal(win, fade)
        self._arm_esc()
        if seconds is None:
            self._restart_close_timer()
        else:
            self.close_job = self.root.after(seconds * 1000, self.close_popup)

    def show_message(self, msg, seconds=2):
        win, inner = self._new_window()
        tk.Label(inner, text=msg, font=PINYIN_FONT, fg=FG, bg=BG, padx=4, pady=4,
                 justify="left", wraplength=MEANING_WRAP).pack()
        self._place_and_autoclose(win, seconds)

    # ---- bantu: ubah warna / pasang klik ke seluruh isi satu kosakata
    def _set_bg(self, widget, color):
        try:
            widget.configure(bg=color)
        except tk.TclError:
            pass
        for child in widget.winfo_children():
            self._set_bg(child, color)

    def _bind_tree(self, widget, func, seq="<Button-1>"):
        widget.bind(seq, func)
        for child in widget.winfo_children():
            self._bind_tree(child, func, seq)

    def _bind_hover(self, frame):
        """Kosakata menyala lembut saat kursor lewat (kecuali yang sedang dipilih)."""
        def enter(e):
            if frame is not self.selected:
                try:
                    self._set_bg(frame, HOVER)
                except tk.TclError:
                    pass

        def leave(e):
            if frame is not self.selected and not self._pointer_in(frame):
                try:
                    self._set_bg(frame, BG)
                except tk.TclError:
                    pass

        self._bind_tree(frame, enter, "<Enter>")
        self._bind_tree(frame, leave, "<Leave>")

    def _flat_button(self, parent, text, command, hover_fg):
        btn = tk.Label(parent, text=text, font=UI_FONT, fg=FG_DIM, bg=BG,
                       cursor="hand2", padx=8, pady=1)
        btn.bind("<Enter>", lambda e: btn.configure(bg=HOVER, fg=hover_fg))
        btn.bind("<Leave>", lambda e: btn.configure(bg=BG, fg=FG_DIM))
        btn.bind("<Button-1>", lambda e: command())
        return btn

    def on_word(self, tok, seg, frame):
        """Kosakata diklik: tampilkan arti Inggris di bagian bawah popup."""
        if self.popup is None or self.meaning_title is None:
            return
        if self.selected is not None and self.selected is not frame:
            try:
                self._set_bg(self.selected, BG)
            except tk.TclError:
                pass
        self.selected = frame
        self._set_bg(frame, HILITE)

        pin = " ".join(py for _, py in seg if py)
        self.meaning_title.configure(
            text=f"{tok}   {pin}".strip(), fg=FG, font=(HANZI_FONT[0], 13))
        if self.meaning_lbl is None:
            self.meaning_lbl = tk.Label(
                self.inner, text="", font=MEANING_FONT, fg=FG, bg=BG,
                justify="left", anchor="w", wraplength=MEANING_WRAP,
            )
            self.meaning_lbl.pack(anchor="w", pady=(2, 0))
        self.meaning_lbl.configure(text=self.dictionary.meaning(tok))

        win = self.popup
        self._clamp(win, win.winfo_x(), win.winfo_y())
        self._restart_close_timer()

    def show(self, text, mode=None, keep_pos=False):
        text = text.strip()
        if mode in ("kata", "kalimat"):
            self.mode = mode
        mode = self.mode
        self.cur_text = text
        pos = None
        if keep_pos and self.popup is not None:  # ganti mode tanpa popup melompat
            try:
                pos = (self.popup.winfo_x(), self.popup.winfo_y())
            except tk.TclError:
                pos = None

        win, inner = self._new_window()
        self._build_header(win, inner, mode)
        if mode == "kalimat":
            self._build_sentences(inner, text)
        else:
            self._build_words(inner, text)
        self._place_and_autoclose(win, at=pos, fade=pos is None)

    def _mode_button(self, parent, label, key, active):
        btn = tk.Label(parent, text=label, font=UI_FONT, padx=8, pady=1,
                       cursor="hand2", fg=FG if active else FG_DIM,
                       bg=HILITE if active else BG)
        if not active:
            btn.bind("<Enter>", lambda e: btn.configure(bg=HOVER, fg=FG))
            btn.bind("<Leave>", lambda e: btn.configure(bg=BG, fg=FG_DIM))
            btn.bind("<Button-1>",
                     lambda e: self.show(self.cur_text, mode=key, keep_pos=True))
        return btn

    def _build_header(self, win, inner, mode):
        """Bar tipis di atas: judul (bisa diseret), pilihan mode, tombol X."""
        bar = tk.Frame(inner, bg=BG)
        bar.pack(fill="x", pady=(0, 6))
        grip = tk.Label(bar, text="☰  拼音  ·  by " + AUTHOR, font=UI_FONT, fg=FG_DIM, bg=BG,
                        cursor="fleur")
        grip.pack(side="left")
        self._flat_button(bar, "✕", self.close_popup, DANGER).pack(side="right")
        self._mode_button(bar, "Kalimat", "kalimat", mode == "kalimat").pack(
            side="right", padx=(0, 4))
        self._mode_button(bar, "Kata", "kata", mode == "kata").pack(
            side="right", padx=(0, 2))

        drag = [0, 0]

        def drag_start(e):
            drag[0], drag[1] = e.x_root - win.winfo_x(), e.y_root - win.winfo_y()

        def drag_move(e):
            win.geometry(f"+{e.x_root - drag[0]}+{e.y_root - drag[1]}")

        for w in (bar, grip):
            w.bind("<ButtonPress-1>", drag_start)
            w.bind("<B1-Motion>", drag_move)

    def _build_words(self, inner, text):
        """Mode Kata: pinyin di atas tiap hanzi, klik kata untuk arti."""
        truncated = len(text) > MAX_CHARS
        words = build_words(text[:MAX_CHARS])
        if truncated:
            words.append(("…", [("…", "")]))

        def new_row():
            r = tk.Frame(inner, bg=BG)
            r.pack(anchor="w")
            return r

        row, count = new_row(), 0
        for tok, seg in words:
            if not tok.strip():
                if "\n" in tok and count:
                    row, count = new_row(), 0
                continue
            if count and count + len(tok) > CHARS_PER_ROW:
                row, count = new_row(), 0
            clickable = bool(HANZI.search(tok))
            wf = tk.Frame(row, bg=BG, padx=4, pady=3)
            wf.pack(side="left", padx=1)
            for ch, py in seg:
                cell = tk.Frame(wf, bg=BG)
                cell.pack(side="left", padx=1)
                tk.Label(cell, text=py or " ", font=PINYIN_FONT,
                         fg=pinyin_color(py), bg=BG).pack()
                tk.Label(cell, text=ch, font=HANZI_FONT, fg=FG, bg=BG).pack()
            count += len(tok)
            if clickable:
                self._bind_tree(wf, lambda e, t=tok, sg=seg, f=wf: self.on_word(t, sg, f))
                self._bind_hover(wf)
                self._set_cursor(wf, "hand2")

        # garis pemisah + petunjuk; arti kosakata muncul di bawah garis ini
        tk.Frame(inner, bg=BORDER, height=1).pack(fill="x", pady=(8, 6))
        self.meaning_title = tk.Label(
            inner, text="Klik kata untuk lihat arti", font=UI_FONT,
            fg=FG_DIM, bg=BG, anchor="w")
        self.meaning_title.pack(anchor="w")

    def _build_sentences(self, inner, text):
        """Mode Kalimat: tiap kalimat satu kartu (hanzi + pinyin), klik untuk terjemahan."""
        if len(text) > SENT_MAX_CHARS:
            text = text[:SENT_MAX_CHARS] + "…"
        for sent in split_sentences(text):
            card = tk.Frame(inner, bg=BG, padx=6, pady=5)
            card.pack(fill="x", pady=1)
            tk.Label(card, text=sent, font=(HANZI_FONT[0], 15), fg=FG, bg=BG,
                     justify="left", anchor="w", wraplength=SENT_WRAP).pack(anchor="w")
            tk.Label(card, text=pinyin_line(build_words(sent)), font=PINYIN_FONT,
                     fg=FG_DIM, bg=BG, justify="left", anchor="w",
                     wraplength=SENT_WRAP).pack(anchor="w")
            self._bind_tree(card, lambda e, t=sent, c=card: self.on_sentence(t, c))
            self._bind_hover(card)
            self._set_cursor(card, "hand2")
        tk.Frame(inner, bg=BORDER, height=1).pack(fill="x", pady=(8, 6))
        tk.Label(inner, text="Klik kalimat untuk terjemahan Inggris", font=UI_FONT,
                 fg=FG_DIM, bg=BG, anchor="w").pack(anchor="w")
        if self.translator.state == "idle":  # model siap saat kalimat pertama diklik
            self.root.after(400, self.translator.preload)

    def on_sentence(self, sent, card):
        """Kalimat diklik: terjemahkan ke Inggris (offline), tampil di bawah kalimat."""
        if self.popup is None:
            return
        if self.selected is not None and self.selected is not card:
            try:
                self._set_bg(self.selected, BG)
            except tk.TclError:
                pass
        self.selected = card
        self._set_bg(card, HILITE)

        lbl = getattr(card, "trans_lbl", None)
        if lbl is None:
            lbl = tk.Label(card, text="", font=MEANING_FONT, fg=FG, bg=HILITE,
                           justify="left", anchor="w", wraplength=SENT_WRAP)
            lbl.pack(anchor="w", pady=(4, 0))
            card.trans_lbl = lbl
        cached = self.trans_cache.get(sent)
        if cached:
            lbl.configure(text=cached, fg=FG)
        else:
            if self.translator.state == "ready":
                wait = "Menerjemahkan…"
            else:
                wait = "Menerjemahkan… (pertama kali memuat model, bisa agak lama)"
            lbl.configure(text=wait, fg=FG_DIM)
            self.next_id += 1
            tid = self.next_id
            self.pending[tid] = lbl
            threading.Thread(target=self._translate_worker, args=(tid, sent),
                             daemon=True).start()
        self._clamp(self.popup, self.popup.winfo_x(), self.popup.winfo_y())
        self._restart_close_timer()

    def _translate_worker(self, tid, sent):
        try:
            out, err = self.translator.translate(sent)
        except Exception as e:
            log_error()
            out, err = None, f"Terjemahan gagal: {e}"
        self.jobs.put(("trans", tid, sent, out or err or "", bool(out)))

    def finish_translation(self, tid, sent, text, ok):
        lbl = self.pending.pop(tid, None)
        if ok:
            self.trans_cache[sent] = text
        if lbl is None:
            return
        try:
            lbl.configure(text=text, fg=FG if ok else FG_DIM)
            if self.popup is not None:
                self._clamp(self.popup, self.popup.winfo_x(), self.popup.winfo_y())
        except tk.TclError:
            pass

    def _set_cursor(self, widget, cursor):
        try:
            widget.configure(cursor=cursor)
        except tk.TclError:
            pass
        for child in widget.winfo_children():
            self._set_cursor(child, cursor)

    # ---------------------------------------- panel cadangan (tanpa tray)
    def make_panel(self):
        panel = tk.Toplevel(self.root)
        panel.title("Pinyin Hotkey")
        panel.resizable(False, False)
        status = tk.StringVar(value="Aktif")
        tk.Label(panel, textvariable=status, width=22, pady=8).pack()

        def toggle():
            self.set_paused(not self.paused)
            status.set("Dijeda" if self.paused else "Aktif")

        tk.Button(panel, text="Tangkap layar (OCR)", command=self.begin_snip).pack(
            fill="x", padx=10, pady=(0, 6)
        )
        tk.Button(panel, text="Jeda / Lanjut", command=toggle).pack(
            fill="x", padx=10
        )
        tk.Button(panel, text="Keluar", command=self.stop).pack(
            fill="x", padx=10, pady=8
        )
        panel.protocol("WM_DELETE_WINDOW", self.stop)

    def stop(self):
        self.quit = True


# ------------------------------------------------------------- start-up
def on_hotkey(app, name):
    """Dipanggil dari thread hotkey."""
    if name == "esc":
        app.jobs.put("close")
    elif name == "snip":
        app.jobs.put("snip")
    elif name == "main":
        def worker():
            # tunggu Ctrl/Shift/Alt dilepas dulu, supaya Ctrl+C yang dikirim
            # program tidak berubah jadi Ctrl+Shift+C
            end = time.time() + 2
            while time.time() < end and modifiers_down():
                time.sleep(0.02)
            time.sleep(0.03)
            app.jobs.put("capture")
        threading.Thread(target=worker, daemon=True).start()


def start_hotkey(app):
    """Daftarkan tombol pemicu global. Mengembalikan True kalau berhasil."""
    if user32 is None:
        return False
    try:
        mods, vk = parse_hotkey(HOTKEY)
    except ValueError:
        return False
    hk = HotkeyThread(lambda name: on_hotkey(app, name))
    hk.start()
    if not hk.ready.wait(2):
        return False
    done = threading.Event()
    hk.request(("add", "main", mods, vk, done))
    done.wait(2)
    if not hk.result.get("main"):
        hk.request(("quit",))   # tombol sudah dipakai program lain
        return False
    app.hk, app.hk_mods, app.hk_vk = hk, mods, vk
    if SNIP_HOTKEY:
        try:
            smods, svk = parse_hotkey(SNIP_HOTKEY)
            done2 = threading.Event()
            hk.request(("add", "snip", smods, svk, done2))
            done2.wait(2)
            if hk.result.get("snip"):
                app.snip_mods, app.snip_vk = smods, svk
        except ValueError:
            pass
    return True


def load_tray_image(Image, ImageDraw):
    """Logo Glyph dari glyph_logo.png (sefolder dengan program), 64x64.
    Kalau filenya tidak ada atau rusak, pakai ikon polos buatan sendiri."""
    try:
        img = Image.open(LOGO_FILE).convert("RGBA")
        resample = getattr(Image, "Resampling", Image).LANCZOS
        return img.resize((64, 64), resample)
    except Exception:
        img = Image.new("RGB", (64, 64), BG)
        draw = ImageDraw.Draw(img)
        draw.ellipse((6, 6, 58, 58), outline="#dddddd", width=4)
        draw.text((20, 24), "Py", fill="white")
        return img


def start_tray(app):
    """Ikon di system tray. Mengembalikan True kalau berhasil."""
    try:
        import pystray
        from PIL import Image, ImageDraw
    except ImportError:
        return False

    img = load_tray_image(Image, ImageDraw)

    def toggle(icon, item):
        app.set_paused(not app.paused)

    def exit_app(icon, item):
        app.quit = True
        icon.stop()

    def snip(icon, item):
        app.jobs.put("snip")

    def about(icon, item):  # di thread sendiri supaya menu tray tidak tertahan
        text = (APP_NAME + " (字形)\nPinyin + arti Mandarin langsung di layar.\n\n"
                "Dibuat oleh " + AUTHOR)
        threading.Thread(target=lambda: ctypes.windll.user32.MessageBoxW(
            None, text, "Tentang " + APP_NAME, 0x40), daemon=True).start()

    menu = pystray.Menu(
        pystray.MenuItem("Tangkap layar (OCR)", snip),
        pystray.MenuItem("Jeda", toggle, checked=lambda item: app.paused),
        pystray.MenuItem("Tentang (dibuat oleh " + AUTHOR + ")", about),
        pystray.MenuItem("Keluar", exit_app),
    )
    icon = pystray.Icon("glyph_hotkey", img, APP_NAME + " - by " + AUTHOR, menu)
    threading.Thread(target=icon.run, daemon=True).start()
    return True


def run_selftest():
    """Untuk Glyph.exe: cek komponen yang terbungkus, simpan ke glyph_selftest.txt dan tampilkan."""
    import importlib
    rows = [time.strftime("Glyph selftest  %Y-%m-%d %H:%M:%S"),
            "Mode: " + ("exe (PyInstaller)" if FROZEN else "skrip Python"),
            "Folder: " + BASE_DIR, ""]

    def chk(label, fn):
        try:
            extra = fn()
            rows.append("[OK]    " + label + (" -> " + str(extra) if extra else ""))
        except Exception as e:
            rows.append("[GAGAL] " + label + ": " + type(e).__name__ + ": " + str(e)[:200])

    def imp(name):
        importlib.import_module(name)
        return ""

    for m in ("tkinter", "pypinyin", "jieba", "pystray", "PIL", "PIL.ImageGrab"):
        chk("modul " + m, lambda m=m: imp(m))
    chk("pinyin", lambda: " ".join(x[0] for x in pinyin("你好世界")))
    chk("jieba (kamus pemotong kata)",
        lambda: "/".join(__import__("jieba").lcut("我喜欢学习中文")))
    chk("kamus cedict_ts.u8", lambda: "%.1f MB di %s" % (os.path.getsize(CEDICT_FILE) / 1e6, CEDICT_FILE))
    chk("logo glyph_logo.png", lambda: LOGO_FILE if os.path.exists(LOGO_FILE) else 1 / 0)
    def dll(name):
        ctypes.WinDLL(name)
        return ""

    for d in ("vcruntime140.dll", "vcruntime140_1.dll", "msvcp140.dll"):
        chk("DLL runtime VC++: " + d, lambda d=d: dll(d))
    chk("OCR: winocr", lambda: imp("winocr"))
    chk("OCR: winrt media.ocr", lambda: imp("winrt.windows.media.ocr"))
    chk("Terjemahan: sentencepiece", lambda: imp("sentencepiece"))
    chk("Terjemahan: ctranslate2", lambda: imp("ctranslate2"))
    chk("Terjemahan: argostranslate", lambda: imp("argostranslate.translate"))
    rows.append("")
    rows.append("[GAGAL] pada 'DLL runtime VC++' = pasang Visual C++ Redistributable (x64), restart:")
    rows.append("        https://aka.ms/vs/17/release/vc_redist.x64.exe")
    rows.append("[GAGAL] pada OCR/Terjemahan = fitur itu tidak aktif, Glyph tetap jalan.")
    rows.append("[GAGAL] pada pypinyin/jieba/pystray/tkinter/PIL/kamus = bagian inti, build perlu diperbaiki.")
    text = "\n".join(rows)
    try:
        with open(os.path.join(BASE_DIR, "glyph_selftest.txt"), "w", encoding="utf-8") as f:
            f.write(text + "\n")
    except OSError:
        pass
    try:
        ctypes.windll.user32.MessageBoxW(None, text, APP_NAME + " selftest", 0x40)
    except Exception:
        print(text)


if __name__ == "__main__":
    import multiprocessing
    multiprocessing.freeze_support()
    if "--selftest" in sys.argv[1:]:
        run_selftest()
        raise SystemExit
    if already_running():
        ctypes.windll.user32.MessageBoxW(
            None, APP_NAME + " sudah berjalan (cek ikon di system tray).",
            APP_NAME, 0x40)
        raise SystemExit
    app = App()
    if not start_hotkey(app):
        # tombol gagal didaftarkan (dipakai program lain?): pakai pemantau clipboard
        app.auto = True
        app.root.after(800, lambda: app.show_message(
            "Hotkey dipakai program lain - mode otomatis (muncul tiap Ctrl+C)"))
    if not start_tray(app):
        app.make_panel()
    app.root.mainloop()
