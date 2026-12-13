# Glyph 字形

**Alat tray Windows untuk membaca teks Mandarin.** Blok teks, tekan satu shortcut, dan pinyin serta arti kata langsung muncul di layar. Berjalan lokal di komputer. Dibuat oleh **Daniel**.

*Windows tray tool for reading Chinese: pinyin, word meanings, screen OCR and offline sentence translation behind one hotkey.*

## Fitur

- **Pinyin + nada** untuk teks Mandarin yang diblok, dikelompokkan per kosakata.
- **Arti kata** (kamus CC-CEDICT): klik kata di popup.
- **Terjemahan kalimat offline** Mandarin ke Inggris (Argos Translate).
- **OCR layar**: seret kotak di area gambar, video, game, atau PDF scan untuk dibaca (OCR bawaan Windows).
- Ikon di system tray dengan menu Jeda / Tentang / Keluar.

## Unduh dan pakai (tanpa perlu Python)

1. Buka halaman **[Releases](https://github.com/Daniel-eld/Glyph-Mini-Translation-Tools/releases/latest)** dan unduh zip terbaru.
2. Klik kanan zip, pilih **Extract All**. Jangan dijalankan dari dalam zip.
3. Taruh foldernya di tempat biasa, misalnya `D:\Glyph` (hindari Program Files).
4. Klik dua kali **`Glyph.exe`**. Ikonnya muncul di system tray dekat jam.
   Kalau Windows menampilkan peringatan biru "Windows protected your PC", pilih **More info > Run anyway**. Ini normal karena program belum bertanda tangan digital.

> Jangan pindahkan `Glyph.exe` sendirian. Folder `_internal` di sebelahnya wajib ikut.

**Syarat:** Windows 10/11 64-bit.

**Untuk terjemahan kalimat:** pasang [Microsoft Visual C++ Redistributable](https://aka.ms/vs/17/release/vc_redist.x64.exe) lalu restart. Saat pertama kali dipakai, model terjemahan (ratusan MB) diunduh sekali, setelah itu offline.

**Untuk OCR:** tambahkan bahasa Chinese (Simplified) di Settings > Time & language > Language, dan pastikan *Optical character recognition* tercentang.

## Cara pakai

| Shortcut | Fungsi |
|---|---|
| `Ctrl+Shift+Z` | Blok teks Mandarin lalu tekan: popup pinyin. Klik kata untuk artinya. |
| Tombol **Kalimat** | Lalu klik kalimat untuk terjemahan Inggris. |
| `Ctrl+Shift+X` | Seret kotak di layar untuk OCR. |
| `Esc` / klik kanan / ✕ | Tutup popup. |

Klik kanan ikon tray untuk Jeda, Tentang, atau Keluar.

## Kalau ada masalah

- Jalankan `Glyph.exe --selftest` dari Command Prompt. Hasilnya tampil dan tersimpan di `glyph_selftest.txt`.
- Error program dicatat di `pinyin_error.log` (sefolder dengan `Glyph.exe`).
- `Failed to load Python DLL`: folder `_internal` tidak ikut atau zip belum diekstrak.
- `DLL load failed ... _sentencepiece`: pasang Visual C++ Redistributable (lihat atas), lalu restart.

## Copot

Glyph tidak memasang apa pun ke Windows. Tutup lewat ikon tray (Keluar), hapus shortcut dan foldernya. Model terjemahan yang pernah diunduh ada di `%USERPROFILE%\.local\share\argos-translate` (opsional dihapus).

## Membuat `Glyph.exe` sendiri dari kode sumber

Butuh Windows 64-bit, Python **3.12** (dengan tkinter), internet, dan sekitar 6 GB ruang kosong.

```bat
build_exe.bat
```

Hasilnya ada di `dist\Glyph\`. Tes dengan `dist\Glyph\Glyph.exe --selftest`. Detail lengkap ada di `PANDUAN_BUILD.txt`.

Untuk menjalankan dari kode sumber tanpa exe, pakai `Install_Glyph.bat`, lalu `Jalankan_Glyph.bat`.

## Sumber data dan kredit

- Kamus: [CC-CEDICT](https://cc-cedict.org/), diterbitkan MDBG, lisensi [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) (berkas `cedict_ts.u8`).
- Terjemahan kalimat: [Argos Translate](https://github.com/argosopentech/argos-translate) (model neural machine translation offline).
- Pinyin: pypinyin. Pemotongan kata: jieba. OCR: OCR bawaan Windows.

---
Dibuat oleh **Daniel**.
