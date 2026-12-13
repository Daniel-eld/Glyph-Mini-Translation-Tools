GLYPH  (字形)  - versi .exe  |  dibuat oleh Daniel
Pinyin + arti Mandarin langsung di layar. Berjalan lokal di komputer. Tidak perlu memasang Python.

=====================================================================
A. PASANG DI LAPTOP / PERANGKAT BARU  (sekali per perangkat)
=====================================================================
Cocok untuk Windows 10 atau 11 64-bit. Tidak untuk Mac, Linux, atau HP.

1. Salin SELURUH folder Glyph ke perangkat baru (flashdisk, Google Drive, dll.).
   Paling aman dibungkus zip dulu. Folder ini isinya Glyph.exe + folder _internal.
   Jangan salin Glyph.exe sendirian: tanpa folder _internal akan muncul
   "Failed to load Python DLL".

2. Di perangkat baru: klik kanan zip > Extract All. Jangan dijalankan dari dalam zip.
   Taruh foldernya di tempat biasa, mis. D:\Glyph atau C:\Glyph (hindari Program Files).

3. Klik dua kali Glyph.exe. Kalau Windows memberi peringatan biru "Windows protected your PC":
   pilih "More info" > "Run anyway". (Normal: Glyph.exe tidak bertanda tangan digital.)
   Ikon Glyph muncul di system tray dekat jam (mungkin di panah kecil ^).

4. Siapkan fitur tambahan (boleh dilewati kalau hanya butuh pinyin dan arti kata):
   - Terjemahan kalimat: pasang Microsoft Visual C++ Redistributable, lalu restart komputer.
     https://aka.ms/vs/17/release/vc_redist.x64.exe
     Saat pertama kali klik sebuah kalimat, model terjemahan (ratusan MB) diunduh sekali.
     Perlu internet; sesudahnya offline.
   - OCR (baca teks dari gambar): Settings > Time & language > Language (& region) >
     Add a language > Chinese (Simplified); pastikan "Optical character recognition" tercentang.

5. Cek cepat: buka Command Prompt di folder Glyph, ketik  Glyph.exe --selftest
   Semua baris [OK] = siap. [GAGAL] pada OCR/Terjemahan = fitur itu saja yang belum aktif.

=====================================================================
B. CARA PAKAI
=====================================================================
- Blok teks Mandarin lalu tekan Ctrl+Shift+Z : popup berisi pinyin. Klik kata untuk artinya.
- Tombol "Kalimat" di popup, lalu klik kalimat: terjemahan Inggris (offline).
- Ctrl+Shift+X : seret kotak di area layar (gambar, PDF scan) untuk dibaca OCR.
- Esc, klik kanan, atau tombol X menutup popup.
- Klik kanan ikon tray: Jeda / Tentang / Keluar.
- Jalan otomatis saat Windows menyala: tekan Win+R, ketik  shell:startup , Enter, lalu taruh
  shortcut Glyph.exe di folder yang terbuka. (Buat shortcut: klik kanan Glyph.exe >
  Show more options > Send to > Desktop (create shortcut), lalu salin ke folder itu.)

=====================================================================
C. KALAU ADA MASALAH
=====================================================================
- "Failed to load Python DLL"  -> folder _internal tidak ikut atau zip belum diekstrak. Lihat A1-A2.
- Terjemahan: "DLL load failed ... _sentencepiece" -> pasang VC++ Redistributable (A4), RESTART komputer.
  Glyph.exe --selftest menampilkan baris "DLL runtime VC++": [GAGAL] = penyebabnya itu.
- Glyph.exe --selftest menunjukkan bagian mana yang rusak (hasil juga di glyph_selftest.txt).
- Error program dicatat di pinyin_error.log (sefolder dengan Glyph.exe).
- Tidak ada ikon di tray: cek panah kecil ^ di dekat jam. Kalau tetap tidak ada, jalankan
  --selftest dan lihat pinyin_error.log.

=====================================================================
D. COPOT / UNINSTALL
=====================================================================
Glyph tidak memasang apa pun ke Windows (tidak ada entri Control Panel atau registry),
jadi mencopotnya cukup menghapus berkas:

1. Tutup Glyph: klik kanan ikon tray > Keluar.
2. Hapus shortcut Glyph di Desktop dan di folder startup (Win+R, ketik  shell:startup , Enter).
3. Hapus folder Glyph (yang berisi Glyph.exe dan _internal).
4. Opsional, hapus model terjemahan yang pernah diunduh (puluhan sampai ratusan MB).
   Buka File Explorer, tempel alamat ini di kolom alamat, Enter, lalu hapus foldernya:
     %USERPROFILE%\.local\share\argos-translate        (model terjemahan)
     %USERPROFILE%\.local\cache\argos-translate        (cache unduhan)
     %USERPROFILE%\.config\argos-translate             (pengaturan)
   Kalau program lain di komputer itu juga memakai Argos Translate, jangan hapus.
   Kalau folder .local jadi kosong, boleh dihapus juga.
5. Opsional: hapus %TEMP%\jieba.cache (berkas kecil, aman dihapus).
Komponen Windows yang dipasang untuk Glyph (VC++ Redistributable, paket bahasa Mandarin)
dibiarkan saja karena dipakai program lain; kalau mau, copot lewat Settings > Apps / Language.

SUMBER DATA
- Kamus: CC-CEDICT (komunitas, diterbitkan MDBG), lisensi CC BY-SA 4.0. Berkas: cedict_ts.u8
- Terjemahan kalimat: Argos Translate (model neural machine translation offline).
