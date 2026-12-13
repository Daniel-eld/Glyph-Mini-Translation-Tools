@echo off
setlocal
chcp 65001 >nul
cd /d "%~dp0"
title Build Glyph.exe
echo ============================================
echo   Membuat Glyph.exe (mode folder)
echo ============================================
echo Butuh internet dan ruang kosong sekitar 6 GB selama proses build.
echo Prosesnya bisa 10-30 menit. Jangan ditutup.
echo.

where py >nul 2>nul
if errorlevel 1 goto nopy
set "PYOK="
for /f "delims=" %%i in ('py -3.12 -c "import sys,tkinter;print(sys.version_info[0]*100+sys.version_info[1])" 2^>nul') do set "PYOK=%%i"
if not "%PYOK%"=="312" goto nopy

if not exist ".buildenv\Scripts\python.exe" (
    echo [1/4] Membuat lingkungan build terpisah ^(.buildenv^)...
    py -3.12 -m venv .buildenv
) else (
    echo [1/4] Lingkungan build .buildenv sudah ada, dipakai ulang.
)
if not exist ".buildenv\Scripts\python.exe" goto gagal
set "PY=.buildenv\Scripts\python.exe"

echo.
echo [2/4] Memasang paket Glyph + PyInstaller...
"%PY%" -m pip install --upgrade pip --disable-pip-version-check -q
"%PY%" -m pip install --disable-pip-version-check -r requirements.txt -r requirements-ocr.txt -r requirements-translate.txt "pyinstaller>=6.10"
if errorlevel 1 goto gagal

echo.
echo [3/4] Membungkus jadi exe (paling lama)...
"%PY%" -m PyInstaller --noconfirm --clean glyph.spec
if errorlevel 1 goto gagal

echo.
echo [4/4] Merapikan hasil...
copy /y README_EXE.txt "dist\Glyph\README_Glyph.txt" >nul

echo.
echo ============================================
echo   SELESAI
echo   Hasil: %~dp0dist\Glyph\Glyph.exe
echo   Tes dulu:  dist\Glyph\Glyph.exe --selftest
echo ============================================
goto selesai

:nopy
echo Python 3.12 ^(lengkap dengan tkinter^) belum ditemukan di komputer ini.
echo Pasang dengan salah satu cara berikut, lalu jalankan build_exe.bat lagi:
echo.
echo   a. Buka Command Prompt, ketik:   py install 3.12
echo   b. Atau ketik:   winget install --id Python.Python.3.12 -e
echo   c. Atau unduh dari https://www.python.org/downloads/release/python-3120/
echo      ^(centang "Add python.exe to PATH" dan "py launcher"^)
echo.
echo Setelah terpasang, TUTUP jendela ini dulu, lalu buka build_exe.bat lagi.
goto selesai

:gagal
echo.
echo BUILD GAGAL. Salin pesan error di atas ^(atau foto layarnya^) untuk dicek.

:selesai
echo.
pause
