# -*- mode: python ; coding: utf-8 -*-
# Spesifikasi PyInstaller untuk Glyph (mode folder / onedir).
# Dipakai lewat build_exe.bat:  python -m PyInstaller --noconfirm --clean glyph.spec
import importlib.util
import os

from PyInstaller.utils.hooks import collect_all

datas = [("cedict_ts.u8", "."), ("glyph_logo.png", ".")]
binaries = []
hiddenimports = [
    "pystray._win32",          # dipilih pystray secara dinamis, tidak terdeteksi otomatis
    "PIL.ImageGrab",
    # dipakai winocr (OCR bawaan Windows)
    "winrt.runtime",
    "winrt.windows.foundation",
    "winrt.windows.foundation.collections",
    "winrt.windows.globalization",
    "winrt.windows.graphics.imaging",
    "winrt.windows.media.ocr",
    "winrt.windows.storage.streams",
]


def grab(pkg):
    """Ambil semua kode, data, dan DLL sebuah paket (dilewati kalau tidak terpasang)."""
    try:
        found = importlib.util.find_spec(pkg) is not None
    except (ImportError, ValueError):
        found = False
    if not found:
        print("[glyph.spec] dilewati (tidak terpasang):", pkg)
        return
    d, b, h = collect_all(pkg)
    datas.extend(d)
    binaries.extend(b)
    hiddenimports.extend(h)


for _pkg in (
    "jieba",           # berisi dict.txt untuk pemotongan kata
    "pypinyin",
    "pystray",
    "winocr",
    "winrt",
    "argostranslate",
    "ctranslate2",
    "sentencepiece",
    "sacremoses",
    "minisbd",
    "stanza",
):
    grab(_pkg)

# DLL runtime Visual C++: PyInstaller tidak membawanya (dianggap DLL sistem), padahal
# sentencepiece, ctranslate2, dan torch memerlukannya. Tanpa ini, komputer yang belum
# memasang "VC++ Redistributable" gagal dengan "DLL load failed". Diambil dari komputer build
# (boleh dibawa bersama aplikasi, "app-local deployment"). Dilewati kalau tidak ada.
_sys32 = os.path.join(os.environ.get("SystemRoot", r"C:\Windows"), "System32")
for _dll in ("msvcp140.dll", "msvcp140_1.dll", "msvcp140_2.dll", "msvcp140_atomic_wait.dll",
             "vcruntime140.dll", "vcruntime140_1.dll", "concrt140.dll", "vcomp140.dll"):
    _p = os.path.join(_sys32, _dll)
    if os.path.exists(_p):
        binaries.append((_p, "."))
        print("[glyph.spec] ikut dibawa:", _dll)

a = Analysis(
    ["Glyph.pyw"],
    pathex=["."],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    runtime_hooks=[],
    # spacy hanya opsional di argostranslate (try/except) dan sangat besar: dibuang.
    excludes=["spacy", "thinc", "matplotlib", "IPython", "pytest"],
    noarchive=False,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="Glyph",
    icon="glyph.ico",
    version="glyph_version.txt",  # Properties > Details: pembuat Daniel
    console=False,      # aplikasi tray, tanpa jendela konsol
    upx=False,          # UPX memperlambat start dan lebih sering memicu antivirus
    disable_windowed_traceback=False,
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    name="Glyph",
)
