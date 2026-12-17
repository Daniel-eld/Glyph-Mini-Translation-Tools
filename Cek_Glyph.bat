@echo off
chcp 65001 >nul
cd /d "%~dp0"
title Pengecekan Glyph
if exist ".venv\Scripts\python.exe" goto venv
if exist ".glyph_python.txt" goto terbatas
goto belum

:venv
".venv\Scripts\python.exe" glyph_check.py
goto selesai

:terbatas
py -3.12 glyph_check.py
goto selesai

:belum
echo Glyph belum dipasang. Jalankan Install_Glyph.bat dahulu
echo (di komputer yang dibatasi / desktop cloud: Install_Glyph_Terbatas.bat).

:selesai
echo.
pause
