@echo off
setlocal
chcp 65001 >nul
cd /d "%~dp0"
title Pemasangan Glyph
echo ============================================
echo   Pemasangan Glyph
echo ============================================
where py >nul 2>nul
if errorlevel 1 goto nopy
set "PYOK="
for /f "delims=" %%i in ('py -3.12 -c "import sys,tkinter;print(sys.version_info[0]*100+sys.version_info[1])" 2^>nul') do set "PYOK=%%i"
if not "%PYOK%"=="312" goto nopy
py -3.12 setup_glyph.py %*
goto selesai

:nopy
echo Python 3.12 belum ada di komputer ini. Mencoba memasangnya lewat winget...
where winget >nul 2>nul
if errorlevel 1 goto nowinget
winget install --id Python.Python.3.12 -e --silent --accept-package-agreements --accept-source-agreements
echo.
echo Jika pemasangan Python berhasil: TUTUP jendela ini, lalu jalankan Install_Glyph.bat sekali lagi.
goto selesai

:nowinget
echo winget tidak tersedia. Pasang Python 3.12 secara manual dari:
echo     https://www.python.org/downloads/release/python-3120/
echo Pada pemasang Python, centang "Add python.exe to PATH" dan pasang "py launcher".
echo Setelah itu jalankan Install_Glyph.bat sekali lagi.

:selesai
echo.
pause
