# Glyph: versi Python (tanpa .exe)

Dipakai kalau **tidak boleh menjalankan `.exe`** (komputer kantor, desktop cloud) atau kalau kamu lebih suka menjalankan dari kode sumber. Tidak ada proses build.

## Syarat
- Windows 10/11 64-bit.
- Python **3.12** (paling teruji; 3.11 dan 3.13 diterima) dengan tkinter.
- Internet saat pemasangan (paket Python dan model terjemahan; total beberapa ratus MB sampai sekitar 2-3 GB).

## Pasang
1. Unduh folder ini (**Code > Download ZIP** lalu ekstrak, atau ambil folder `Glyph_Python`). Jangan jalankan dari dalam zip.
2. Klik dua kali **`Install_Glyph.bat`**.
   - Komputer kantor / desktop cloud yang membatasi `.venv`: klik **`Install_Glyph_Kantor.bat`** (pemasangan tanpa `.venv`, memakai `pip --user`). Baca [`PANDUAN_KANTOR.txt`](PANDUAN_KANTOR.txt).
3. Buka Glyph lewat shortcut Desktop atau **`Jalankan_Glyph.bat`**. Ikonnya muncul di system tray.

## Pakai
`Ctrl+Shift+Z` pinyin dan arti kata, tombol **Kalimat** untuk terjemahan, `Ctrl+Shift+X` OCR layar. Detail di [`README_Glyph.txt`](README_Glyph.txt).

## Kalau ada masalah
Klik dua kali `Cek_Glyph.bat`. Hasilnya tampil dan tersimpan di `glyph_check.txt`.

## Copot
`Install_Glyph.bat --uninstall`, lalu hapus foldernya. Untuk pemasangan mode kantor, lihat bagian COPOT di `PANDUAN_KANTOR.txt`.

Mau versi `.exe` yang tinggal klik? Lihat [Releases](https://github.com/Daniel-eld/Glyph-Mini-Translation-Tools/releases/latest). Mau membuat `.exe` sendiri? Lihat folder [`Glyph_Build_EXE`](../Glyph_Build_EXE).
