"""Pemasang Glyph (Windows 10/11).

Membuat lingkungan Python terpisah di folder .venv (tidak bentrok dengan Python atau
paket lain di komputer), memasang paket, mengecek hasilnya, dan membuat shortcut.
Bagian inti (pinyin, kamus, tray) dipasang dulu. OCR dan terjemahan kalimat bersifat
opsional: kalau salah satunya gagal, Glyph tetap bisa dipakai tanpa fitur itu.

Pakai lewat Install_Glyph.bat. Opsi: --uninstall, --no-translate, --no-ocr,
--autostart / --no-autostart, --no-shortcuts, --no-venv

Mode terbatas (--no-venv, dipakai Install_Glyph_Terbatas.bat): tanpa .venv, paket dipasang
ke profil pengguna (pip --user) memakai Python yang sudah ada. Mode ini juga dipakai
otomatis kalau .venv tidak bisa dibuat (mis. diblokir kebijakan komputer).
"""
import argparse
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
VENV = os.path.join(HERE, ".venv")
APP = os.path.join(HERE, "Glyph.pyw")
ICON = os.path.join(HERE, "glyph.ico")
IS_WIN = os.name == "nt"
NO_VENV = False  # True = mode terbatas (tanpa .venv, pip --user)
MARKER = os.path.join(HERE, ".glyph_python.txt")  # mencatat pythonw.exe yang dipakai mode terbatas

MODEL_CODE = '''
import argostranslate.package as pkg, argostranslate.translate as tr
def find():
    langs = tr.get_installed_languages()
    s = next((x for x in langs if x.code == "zh"), None)
    d = next((x for x in langs if x.code == "en"), None)
    return s.get_translation(d) if s and d else None
if find() is None:
    pkg.update_package_index()
    c = next((p for p in pkg.get_available_packages() if p.from_code == "zh" and p.to_code == "en"), None)
    if c is None:
        raise SystemExit("paket Mandarin-Inggris tidak ditemukan di indeks Argos")
    pkg.install_from_path(c.download())
    if find() is None:
        raise SystemExit("model terunduh tetapi tidak terbaca")
print("model Mandarin-Inggris siap")
'''


def say(msg=""):
    print(msg, flush=True)


def step(n, total, msg):
    say(f"\n[{n}/{total}] {msg}")


def venv_exe(name):
    return os.path.join(VENV, "Scripts" if IS_WIN else "bin", name + (".exe" if IS_WIN else ""))


def pythonw_exe():
    """pythonw.exe untuk menjalankan Glyph: dari .venv, atau (mode terbatas) milik Python yang ada."""
    if not NO_VENV:
        return venv_exe("pythonw")
    exe = sys.executable
    cand = os.path.join(os.path.dirname(exe), "pythonw" + (".exe" if IS_WIN else ""))
    return cand if os.path.exists(cand) else exe


def run(cmd, timeout=None):
    return subprocess.run(cmd, cwd=HERE, timeout=timeout).returncode


def ensure_venv():
    py = venv_exe("python")
    if os.path.exists(py) and run([py, "-c", "import sys"]) == 0:
        say("Lingkungan .venv sudah ada, dipakai ulang.")
        return py
    if os.path.exists(VENV):
        say("Lingkungan .venv lama rusak (mungkin dipindah dari komputer lain), dibuat ulang...")
        shutil.rmtree(VENV, ignore_errors=True)
    say("Membuat lingkungan terpisah (.venv)...")
    if run([sys.executable, "-m", "venv", VENV]) != 0 or not os.path.exists(py):
        return None
    return py


def pip_install(py, req, label):
    say(f"Memasang {label} (butuh internet)...")
    cmd = [py, "-m", "pip", "install", "--disable-pip-version-check"]
    if NO_VENV:
        cmd.append("--user")
    return run(cmd + ["-r", os.path.join(HERE, req)]) == 0


def import_error(py, module):
    r = subprocess.run([py, "-c", f"import {module}"], cwd=HERE, capture_output=True,
                       text=True, errors="replace", timeout=600)
    if r.returncode == 0:
        return None
    rows = [x for x in (r.stderr or "").splitlines() if x.strip()]
    return rows[-1] if rows else "error tidak diketahui"


def try_vcredist():
    say("Mencoba memasang Microsoft Visual C++ Redistributable lewat winget "
        "(mungkin muncul permintaan izin administrator)...")
    try:
        run(["winget", "install", "--id", "Microsoft.VCRedist.2015+.x64", "-e", "--silent",
             "--accept-package-agreements", "--accept-source-agreements"])
    except FileNotFoundError:
        say("winget tidak tersedia. Pasang manual: https://aka.ms/vs/17/release/vc_redist.x64.exe "
            "lalu restart komputer.")


def ps(command):
    return subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass",
                           "-Command", command], capture_output=True, text=True,
                          errors="replace").returncode == 0


def q(path):
    return path.replace("'", "''")


def make_shortcut(folder, label):
    pythonw = pythonw_exe()
    cmd = (f"$d=[Environment]::GetFolderPath('{folder}');"
           f"$s=(New-Object -ComObject WScript.Shell).CreateShortcut((Join-Path $d 'Glyph.lnk'));"
           f"$s.TargetPath='{q(pythonw)}';$s.Arguments='\"{q(APP)}\"';"
           f"$s.WorkingDirectory='{q(HERE)}';$s.IconLocation='{q(ICON)}';"
           f"$s.Description='Glyph';$s.Save()")
    ok = ps(cmd)
    say(("Shortcut dibuat: " if ok else "Gagal membuat shortcut: ") + label)
    return ok


def remove_shortcuts():
    for folder in ("Desktop", "Programs", "Startup"):
        ps(f"$d=[Environment]::GetFolderPath('{folder}');"
           f"Remove-Item -ErrorAction SilentlyContinue (Join-Path $d 'Glyph.lnk')")


def uninstall():
    say("Menghapus shortcut dan lingkungan .venv ...")
    if IS_WIN:
        remove_shortcuts()
    shutil.rmtree(VENV, ignore_errors=True)
    try:
        os.remove(MARKER)
    except OSError:
        pass
    say("Selesai. Folder Glyph tidak dihapus: hapus sendiri kalau tidak dipakai lagi.\n"
        "Model terjemahan yang diunduh Argos disimpan di folder data pengguna Windows, "
        "bukan di folder Glyph.")


def ask(question, default=False):
    if not sys.stdin or not sys.stdin.isatty():
        return default
    try:
        ans = input(question + (" (Y/n): " if default else " (y/N): ")).strip().lower()
    except EOFError:
        return default
    return default if not ans else ans.startswith("y")


def main():
    global NO_VENV
    ap = argparse.ArgumentParser()
    ap.add_argument("--uninstall", action="store_true")
    ap.add_argument("--no-translate", action="store_true")
    ap.add_argument("--no-ocr", action="store_true")
    ap.add_argument("--autostart", action="store_true")
    ap.add_argument("--no-autostart", action="store_true")
    ap.add_argument("--no-shortcuts", action="store_true")
    ap.add_argument("--no-venv", action="store_true",
                    help="mode terbatas: tanpa .venv, pip --user")
    ap.add_argument("--test-mode", action="store_true", help=argparse.SUPPRESS)
    args = ap.parse_args()
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

    if args.uninstall:
        uninstall()
        return 0

    total = 6
    step(1, total, "Memeriksa sistem")
    if not IS_WIN and not args.test_mode:
        say("[GAGAL] Glyph hanya berjalan di Windows 10/11.")
        return 1
    say(f"Python {sys.version.split()[0]} | folder: {HERE}")
    if " " in HERE or any(x in HERE.lower() for x in ("program files", "windowsapps")):
        say("[!!] Folder ini berada di lokasi yang bisa bermasalah (spasi atau Program Files). "
            "Lebih aman memindahkan folder Glyph ke tempat seperti D:\\Glyph atau C:\\Glyph.")
    if not os.path.exists(APP):
        say("[GAGAL] Glyph.pyw tidak ada. Pastikan zip sudah di-EXTRACT (jangan dijalankan dari dalam zip).")
        return 1

    step(2, total, "Menyiapkan lingkungan Python")
    NO_VENV = args.no_venv
    py = None
    if not NO_VENV:
        py = ensure_venv()
        if not py:
            say("[!!] .venv tidak bisa dibuat (mungkin diblokir kebijakan komputer). "
                "Beralih ke mode terbatas: tanpa .venv, paket dipasang ke profil pengguna (pip --user).")
            NO_VENV = True
    if NO_VENV:
        py = sys.executable
        say("Mode terbatas: memakai Python yang sudah ada, tanpa .venv (pip --user).")
    else:
        run([py, "-m", "pip", "install", "--upgrade", "pip", "--disable-pip-version-check", "-q"])

    step(3, total, "Memasang komponen inti (pinyin, jieba, ikon tray)")
    if not pip_install(py, "requirements.txt", "komponen inti"):
        say("[GAGAL] Komponen inti tidak terpasang. Periksa koneksi internet, proxy jaringan, "
            "atau antivirus yang memblokir pip, lalu jalankan Install_Glyph.bat lagi.")
        return 1

    step(4, total, "Memasang OCR (opsional, untuk Ctrl+Shift+X)")
    if args.no_ocr:
        say("Dilewati (--no-ocr).")
    elif not pip_install(py, "requirements-ocr.txt", "OCR (winocr)"):
        say("[!!] OCR tidak terpasang. Glyph tetap jalan tanpa fitur capture layar.")

    step(5, total, "Memasang terjemahan kalimat (opsional, unduhan besar)")
    if args.no_translate:
        say("Dilewati (--no-translate).")
    else:
        say("Ini paling lama: ratusan MB dan bisa beberapa menit. Mohon ditunggu.")
        if not pip_install(py, "requirements-translate.txt", "terjemahan kalimat (Argos)"):
            say("[!!] Argos tidak terpasang. Glyph tetap jalan tanpa terjemahan kalimat.")
        else:
            err = import_error(py, "argostranslate.translate")
            if err and IS_WIN and ("WinError 126" in err or "DLL" in err):
                say("Argos gagal dimuat karena DLL: " + err)
                try_vcredist()
                err = import_error(py, "argostranslate.translate")
            if err:
                say("[!!] Argos terpasang tetapi gagal dimuat: " + err)
                say("     Glyph tetap jalan tanpa terjemahan kalimat. Detail: jalankan Cek_Glyph.bat.")
            else:
                say("Mengunduh model Mandarin-Inggris (sekali saja)...")
                if run([py, "-c", MODEL_CODE]) != 0:
                    say("[!!] Model belum terunduh. Akan dicoba lagi saat pertama klik kalimat "
                        "(butuh internet).")

    step(6, total, "Pengecekan akhir dan shortcut")
    if run([py, os.path.join(HERE, "glyph_check.py")]) != 0:
        say("\n[GAGAL] Ada komponen inti yang belum beres (lihat tanda [GAGAL] di atas). "
            "Shortcut tidak dibuat. Perbaiki sesuai petunjuk, lalu jalankan Install_Glyph.bat lagi.")
        return 1
    if NO_VENV:
        try:
            with open(MARKER, "w", encoding="utf-8") as f:
                f.write(pythonw_exe())
        except OSError as e:
            say("[!!] Gagal mencatat lokasi Python (" + str(e) + "). Jalankan_Glyph.bat tidak akan bisa "
                "dipakai; pakai shortcut Desktop.")
    elif os.path.exists(MARKER):
        try:
            os.remove(MARKER)
        except OSError:
            pass
    if IS_WIN and not args.no_shortcuts:
        make_shortcut("Desktop", "Desktop")
        make_shortcut("Programs", "Start Menu")
        if args.autostart or (not args.no_autostart and ask(
                "Jalankan Glyph otomatis saat Windows menyala?")):
            make_shortcut("Startup", "Startup (otomatis jalan)")
    say("\nSelesai. Buka Glyph lewat shortcut di Desktop, atau Jalankan_Glyph.bat.")
    say("Kalau ada masalah nanti: jalankan Cek_Glyph.bat.")
    if IS_WIN and not args.no_shortcuts and ask("Jalankan Glyph sekarang?", default=True):
        subprocess.Popen([pythonw_exe(), APP], cwd=HERE, creationflags=0x00000008 | 0x00000200)
    return 0


if __name__ == "__main__":
    sys.exit(main())
