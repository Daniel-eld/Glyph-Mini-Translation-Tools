GLYPH  (字形, dibaca "glif")  |  dibuat oleh Daniel
Pinyin + arti Mandarin langsung di layar, cukup satu shortcut. Berjalan lokal di komputer.

SYARAT
- Windows 10 atau 11 (tidak untuk Mac, Linux, atau HP).
- Internet saat pemasangan pertama (unduh paket; model terjemahan ratusan MB).
- Ruang kosong sekitar 2 GB.

CARA PASANG
1. Klik kanan file zip > Extract All. Jangan dijalankan dari dalam zip.
2. Pindahkan folder Glyph ke tempat biasa, misalnya D:\Glyph atau C:\Glyph
   (hindari Program Files).
3. Klik dua kali  Install_Glyph.bat  dan ikuti layar. Python 3.12 paling teruji (3.11 dan 3.13
   juga diterima). Kalau Python belum ada, pemasang mencoba memasang 3.12 lewat winget;
   setelah itu jalankan Install_Glyph.bat sekali lagi.
4. Selesai: buka Glyph lewat shortcut di Desktop (atau Jalankan_Glyph.bat).
   Ikonnya muncul di system tray dekat jam (mungkin di panah kecil ^).

KOMPUTER KANTOR / DESKTOP CLOUD (tidak boleh .exe, .venv dibatasi): klik dua kali
  Install_Glyph_Kantor.bat  dan baca PANDUAN_KANTOR.txt.

CARA PAKAI
- Blok teks Mandarin lalu tekan Ctrl+Shift+Z : popup berisi pinyin. Klik kata untuk artinya.
- Tombol "Kalimat" di popup, lalu klik kalimat: terjemahan Inggris (offline).
- Ctrl+Shift+X : seret kotak di area layar (gambar, PDF scan) untuk dibaca OCR.
- Esc, klik kanan, atau tombol X menutup popup. Klik kanan ikon tray: Jeda / Keluar.

KALAU ADA MASALAH
- Klik dua kali  Cek_Glyph.bat . Hasilnya tampil dan tersimpan di glyph_check.txt.
  Tanda [!!] berarti satu fitur belum aktif (Glyph tetap jalan); [GAGAL] berarti bagian inti rusak.
- Error program dicatat di pinyin_error.log (sefolder).
- Mode Kata dan pinyin tidak butuh OCR maupun terjemahan, jadi tetap jalan walau keduanya bermasalah.
- OCR butuh paket bahasa Mandarin Windows: Settings > Time & language > Language >
  Chinese (Simplified) > Optical character recognition.
- Terjemahan butuh Microsoft Visual C++ Redistributable terbaru:
  https://aka.ms/vs/17/release/vc_redist.x64.exe (lalu restart komputer).

COPOT
  Install_Glyph.bat --uninstall   (menghapus shortcut dan .venv; hapus folder Glyph sendiri)
  Kalau dipasang lewat Install_Glyph_Kantor.bat: paket ada di profil pengguna, lihat bagian COPOT
  di PANDUAN_KANTOR.txt.
JANGAN menyalin folder .venv ke komputer lain: lingkungannya terikat ke komputer tempat dipasang.

SUMBER DATA
- Kamus: CC-CEDICT (komunitas, diterbitkan MDBG), lisensi CC BY-SA 4.0. Berkas: cedict_ts.u8
- Terjemahan kalimat: Argos Translate (model neural machine translation offline).
