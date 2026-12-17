@echo off
setlocal
chcp 65001 >nul
cd /d "%~dp0"
title Pemasangan Glyph
echo ============================================
echo   Pemasangan Glyph
echo ============================================

set "PYCMD="
call :try 3.12
if not defined PYCMD call :try 3.13
if not defined PYCMD call :try 3.11
if not defined PYCMD call :trypython
if not defined PYCMD goto nopy

echo Memakai Python:  %PYCMD%
%PYCMD% setup_glyph.py %*
goto selesai

:try
where py >nul 2>nul
if errorlevel 1 exit /b 1
set "WANT=%~1"
set "WANT=%WANT:.=%"
set "PYOK="
for /f "delims=" %%i in ('py -%~1 -c "import sys,tkinter;print(sys.version_info[0]*100+sys.version_info[1])" 2^>nul') do set "PYOK=%%i"
if "%PYOK%"=="%WANT%" set "PYCMD=py -%~1"
exit /b 0

:trypython
where python >nul 2>nul
if errorlevel 1 exit /b 1
set "PYOK="
for /f "delims=" %%i in ('python -c "import sys,tkinter;print(sys.version_info[0]*100+sys.version_info[1])" 2^>nul') do set "PYOK=%%i"
if not defined PYOK exit /b 1
if "%PYOK%" GEQ "311" if "%PYOK%" LEQ "313" set "PYCMD=python"
exit /b 0

:nopy
echo Python 3.11 - 3.13 ^(lengkap dengan tkinter^) belum ditemukan di komputer ini.
echo Mencoba memasang Python 3.12 lewat winget...
where winget >nul 2>nul
if errorlevel 1 goto nowinget
winget install --id Python.Python.3.12 -e --silent --accept-package-agreements --accept-source-agreements
echo.
echo Jika pemasangan Python berhasil: TUTUP jendela ini, lalu jalankan Install_Glyph.bat sekali lagi.
goto selesai

:nowinget
echo winget tidak tersedia. Pasang Python 3.12 secara manual dari:
echo     https://www.python.org/downloads/release/python-3120/
echo Pilih "Install Now" ^(untuk pengguna saat ini, TIDAK perlu hak administrator^).
echo Centang "Add python.exe to PATH" dan pasang "py launcher".
echo Kalau pemasangan diblokir di komputer kantor, minta IT memasang Python 3.12.
echo Setelah itu TUTUP jendela ini dan jalankan Install_Glyph.bat sekali lagi.

:selesai
echo.
pause
