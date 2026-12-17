# Glyph 字形

**Alat tray Windows untuk membaca teks Mandarin.** Blok teks, tekan satu shortcut, dan pinyin serta arti kata langsung muncul di layar. Berjalan lokal di komputer. Dibuat oleh **Daniel**.

*Windows tray tool for reading Chinese: pinyin, word meanings, screen OCR and offline sentence translation behind one hotkey.*

## Fitur

- **Pinyin + nada** untuk teks Mandarin yang diblok, dikelompokkan per kosakata.
- **Arti kata** (kamus CC-CEDICT): klik kata di popup.
- **Terjemahan kalimat offline** Mandarin ke Inggris (Argos Translate).
- **OCR layar**: seret kotak di area gambar, video, game, atau PDF scan untuk dibaca (OCR bawaan Windows).
- Ikon di system tray dengan menu Jeda / Tentang / Keluar.

## Pilih versi yang cocok

Glyph punya dua versi dengan fitur yang sama. Semuanya diunduh dari halaman **[Releases](https://github.com/Daniel-eld/Glyph-Mini-Translation-Tools/releases/latest)**.

| Situasi kamu | Pilih | File di Releases |
|---|---|---|
| Laptop/PC sendiri, bebas menjalankan program | **Versi .exe** (paling mudah, tanpa Python) | zip `.exe` (`Glyph`) |
| Komputer yang dibatasi / desktop cloud yang **memblokir .exe** | **Versi Python** | `Glyph-Python.zip` |

Bingung? Coba versi .exe dulu. Kalau Windows atau kebijakan komputermu menolak menjalankannya, pindah ke versi Python.

---

## A. Versi .exe (tanpa perlu Python)

1. Buka **[Releases](https://github.com/Daniel-eld/Glyph-Mini-Translation-Tools/releases/latest)** dan unduh zip `.exe` terbaru.
2. Klik kanan zip, pilih **Extract All**. Jangan dijalankan dari dalam zip.
3. Taruh foldernya di tempat biasa, misalnya `D:\Glyph` (hindari Program Files).
4. Klik dua kali **`Glyph.exe`**. Ikonnya muncul di system tray dekat jam.
   Kalau Windows menampilkan peringatan biru "Windows protected your PC", pilih **More info > Run anyway**. Ini normal karena program belum bertanda tangan digital.

> Jangan pindahkan `Glyph.exe` sendirian. Folder `_internal` di sebelahnya wajib ikut.

**Syarat:** Windows 10/11 64-bit.

## B. Versi Python (kalau .exe diblokir)

**Syarat:** Windows 10/11, **Python 3.12** (dengan tkinter), internet sekali untuk pemasangan, ruang kosong sekitar 3 GB.

1. Di **[Releases](https://github.com/Daniel-eld/Glyph-Mini-Translation-Tools/releases/latest)**, unduh **`Glyph-Python.zip`**.
   *(Alternatif: di halaman utama repo ini klik tombol hijau **Code > Download ZIP**. Isinya sama, hanya ada berkas tambahan untuk pembuat exe yang boleh diabaikan.)*
2. Klik kanan zip, pilih **Extract All**. Taruh foldernya di tempat tanpa spasi dan tidak terhapus saat logout, misalnya `D:\Glyph`.
3. Pasang, pilih salah satu:
   - Komputer biasa: klik dua kali **`Install_Glyph.bat`**.
   - **Komputer yang dibatasi / desktop cloud:** klik dua kali **`Install_Glyph_Terbatas.bat`** (tanpa `.venv`, pakai `pip --user`). Baca juga `PANDUAN_TERBATAS.txt`.
4. Setelah selesai, buka Glyph lewat shortcut di Desktop atau klik **`Jalankan_Glyph.bat`**.

Ada yang tidak beres? Klik **`Cek_Glyph.bat`**. Hasilnya tampil dan tersimpan di `glyph_check.txt`.

Panduan lengkap: `PANDUAN_PYTHON.txt` dan `PANDUAN_TERBATAS.txt`.

---

## Cara pakai (kedua versi)

| Shortcut | Fungsi |
|---|---|
| `Ctrl+Shift+Z` | Blok teks Mandarin lalu tekan: popup pinyin. Klik kata untuk artinya. |
| Tombol **Kalimat** | Lalu klik kalimat untuk terjemahan Inggris. |
| `Ctrl+Shift+X` | Seret kotak di layar untuk OCR. |
| `Esc` / klik kanan / ✕ | Tutup popup. |

Klik kanan ikon tray untuk Jeda, Tentang, atau Keluar.

**Untuk terjemahan kalimat:** pasang [Microsoft Visual C++ Redistributable](https://aka.ms/vs/17/release/vc_redist.x64.exe) lalu restart. Saat pertama kali dipakai, model terjemahan (ratusan MB) diunduh sekali, setelah itu offline.

**Untuk OCR:** tambahkan bahasa Chinese (Simplified) di Settings > Time & language > Language, dan pastikan *Optical character recognition* tercentang.

## Kalau ada masalah

- Versi .exe: jalankan `Glyph.exe --selftest` dari Command Prompt. Hasilnya tampil dan tersimpan di `glyph_selftest.txt`.
- Versi Python: jalankan `Cek_Glyph.bat`.
- Error program dicatat di `pinyin_error.log` (sefolder dengan Glyph).
- `Failed to load Python DLL` (.exe): folder `_internal` tidak ikut atau zip belum diekstrak.
- `DLL load failed ... _sentencepiece`: pasang Visual C++ Redistributable (lihat atas), lalu restart.

## Copot

- **Versi .exe:** tutup lewat ikon tray (Keluar), hapus shortcut dan foldernya.
- **Versi Python:** tutup Glyph, jalankan `Install_Glyph.bat --uninstall` (di komputer yang dibatasi: `py -3.12 setup_glyph.py --uninstall`), lalu hapus foldernya.

Model terjemahan yang pernah diunduh ada di `%USERPROFILE%\.local\share\argos-translate` (opsional dihapus).

## Isi folder repo

| Berkas | Untuk |
|---|---|
| `Glyph.pyw`, `cedict_ts.u8`, `glyph_logo.png`, `glyph.ico` | Program dan datanya (dipakai kedua versi) |
| `Install_Glyph.bat`, `Install_Glyph_Terbatas.bat`, `Jalankan_Glyph.bat`, `Cek_Glyph.bat`, `setup_glyph.py`, `glyph_check.py`, `requirements*.txt`, `PANDUAN_PYTHON.txt`, `PANDUAN_TERBATAS.txt` | **Versi Python** |
| `build_exe.bat`, `glyph.spec`, `glyph_version.txt`, `README_EXE.txt`, `PANDUAN_BUILD.txt` | Khusus pembuat `.exe` (pengguna biasa boleh abaikan) |

## Membuat `Glyph.exe` sendiri dari kode sumber

Butuh Windows 64-bit, Python **3.12** (dengan tkinter), internet, dan sekitar 6 GB ruang kosong.

```bat
build_exe.bat
```

Hasilnya ada di `dist\Glyph\`. Tes dengan `dist\Glyph\Glyph.exe --selftest`. Detail lengkap ada di `PANDUAN_BUILD.txt`.

## Sumber data dan kredit

- Kamus: [CC-CEDICT](https://cc-cedict.org/), diterbitkan MDBG, lisensi [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) (berkas `cedict_ts.u8`).
- Terjemahan kalimat: [Argos Translate](https://github.com/argosopentech/argos-translate) (model neural machine translation offline).
- Pinyin: pypinyin. Pemotongan kata: jieba. OCR: OCR bawaan Windows.

---
Dibuat oleh **Daniel**.
