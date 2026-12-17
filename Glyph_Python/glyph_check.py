"""Pengecek lingkungan Glyph (jalankan lewat Cek_Glyph.bat).
Hasilnya ditampilkan dan disimpan ke glyph_check.txt, jadi mudah dikirim kalau perlu bantuan."""
import importlib
import os
import platform
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
OCR_TAGS = ["zh-Hans-CN", "zh-CN", "zh-Hans"]  # sama dengan OCR_LANGS di Glyph.pyw
lines = []
problems = {"inti": 0, "ocr": False, "terjemahan": False}


def out(tag, msg):
    text = f"[{tag}] {msg}"
    print(text, flush=True)
    lines.append(text)


def sub(code, timeout=600):
    r = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True,
                       errors="replace", timeout=timeout)
    return r.returncode, (r.stdout or "").strip(), (r.stderr or "").strip()


def last(text):
    rows = [x for x in (text or "").splitlines() if x.strip()]
    return rows[-1] if rows else "error tidak diketahui"


OCR_CODE = """
import sys
from PIL import Image
import winocr
img = Image.new("RGB", (300, 80), "white")
errs = []
for tag in %r:
    try:
        winocr.recognize_pil_sync(img, tag)
        print("OK " + tag)
        sys.exit(0)
    except Exception as e:
        errs.append(type(e).__name__ + ": " + str(e)[:120])
print(errs[-1] if errs else "gagal")
sys.exit(3)
""" % (OCR_TAGS,)

MODEL_CODE = """
import argostranslate.translate as tr
langs = tr.get_installed_languages()
zh = next((x for x in langs if x.code == "zh"), None)
en = next((x for x in langs if x.code == "en"), None)
print("ada" if zh and en and zh.get_translation(en) else "belum")
"""


def main():
    print("=== Pengecekan Glyph ===")
    lines.append(time.strftime("Waktu: %Y-%m-%d %H:%M:%S"))
    out("INFO", f"Python {platform.python_version()} | {platform.platform()}")
    if os.name != "nt":
        out("!!", "Glyph hanya berjalan di Windows 10/11 (memakai fitur bawaan Windows).")
    if sys.version_info >= (3, 13):
        out("!!", "Python 3.13 atau lebih baru: paket AI sering belum cocok. Disarankan Python 3.12.")

    # 1) komponen inti
    core = [("tkinter", "tkinter (bagian dari Python; pasang ulang Python dan sertakan tcl/tk)"),
            ("pypinyin", "pypinyin"), ("jieba", "jieba"),
            ("pystray", "pystray"), ("PIL", "pillow")]
    for mod, hint in core:
        try:
            importlib.import_module(mod)
            out("OK", f"komponen inti: {mod}")
        except Exception as e:
            problems["inti"] += 1
            out("GAGAL", f"komponen inti: {mod} -> {type(e).__name__}: {str(e)[:120]}  (perbaiki: {hint})")

    # 2) berkas program
    for name, must in (("Glyph.pyw", True), ("glyph_logo.png", False)):
        if os.path.exists(os.path.join(HERE, name)):
            out("OK", f"berkas {name}")
        elif must:
            problems["inti"] += 1
            out("GAGAL", f"berkas {name} tidak ada di folder ini")
        else:
            out("!!", f"berkas {name} tidak ada (ikon tray memakai ikon cadangan)")
    ced = os.path.join(HERE, "cedict_ts.u8")
    if os.path.exists(ced):
        out("OK", f"kamus cedict_ts.u8 ({os.path.getsize(ced) / 1e6:.1f} MB)")
    else:
        out("!!", "kamus cedict_ts.u8 belum ada: akan diunduh otomatis saat Glyph pertama jalan (butuh internet)")

    # 3) OCR
    code, so, se = sub(OCR_CODE, 120)
    if code == 0:
        out("OK", "OCR Mandarin siap (" + so.replace("OK ", "bahasa ") + ")")
    elif "No module named" in se and "winocr" in se:
        problems["ocr"] = True
        out("!!", "OCR: paket winocr belum terpasang (fitur Ctrl+Shift+X tidak aktif)")
    elif code == 3:
        problems["ocr"] = True
        out("!!", "OCR: paket bahasa Mandarin Windows belum ada. Pasang: Settings > Time & language > "
                  "Language > Chinese (Simplified) > centang Optical character recognition. "
                  "Detail: " + so[:150])
    else:
        problems["ocr"] = True
        out("!!", "OCR tidak bisa dicek: " + last(se))

    # 4) terjemahan kalimat (Argos)
    code, so, se = sub("import argostranslate.translate", 600)
    if code != 0:
        problems["terjemahan"] = True
        msg = last(se)
        hint = ""
        if "WinError 126" in se or "DLL" in se:
            hint = (" -> kemungkinan besar Microsoft Visual C++ Redistributable belum ada/usang: "
                    "pasang dari https://aka.ms/vs/17/release/vc_redist.x64.exe lalu restart komputer")
        out("!!", "Terjemahan kalimat (Argos) tidak bisa dimuat: " + msg[:200] + hint)
    else:
        code, so, se = sub(MODEL_CODE, 600)
        if code == 0 and so.endswith("ada"):
            out("OK", "Terjemahan kalimat siap (model Mandarin-Inggris terpasang)")
        elif code == 0:
            out("OK", "Argos terpasang; model Mandarin-Inggris belum diunduh "
                      "(akan diunduh saat pertama klik kalimat, butuh internet)")
        else:
            out("!!", "Argos terpasang tetapi pengecekan model gagal: " + last(se)[:160])

    print()
    if problems["inti"]:
        out("HASIL", "Ada komponen INTI yang bermasalah: Glyph mungkin tidak bisa jalan. "
                     "Jalankan Install_Glyph.bat lagi, atau kirim glyph_check.txt untuk dibantu.")
    else:
        extra = []
        if problems["ocr"]:
            extra.append("OCR")
        if problems["terjemahan"]:
            extra.append("terjemahan kalimat")
        out("HASIL", "Komponen inti siap. Mode Kata dan pinyin berfungsi."
            + (" Belum aktif: " + ", ".join(extra) + " (lihat tanda [!!] di atas)." if extra else " Semua fitur siap."))
    try:
        with open(os.path.join(HERE, "glyph_check.txt"), "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")
        print("\n(Hasil disimpan di glyph_check.txt)")
    except OSError:
        pass
    return 1 if problems["inti"] else 0


if __name__ == "__main__":
    sys.exit(main())
