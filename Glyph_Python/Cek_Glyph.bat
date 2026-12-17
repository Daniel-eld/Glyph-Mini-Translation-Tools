@echo off
chcp 65001 >nul
cd /d "%~dp0"
title Pengecekan Glyph
if exist ".venv\Scripts\python.exe" goto venv
if exist ".glyph_python" goto user
goto belum

:venv
".venv\Scripts\python.exe" glyph_check.py
goto selesai

:user
(set /p PYW=& set /p PYC=)<".glyph_python"
"%PYC%" glyph_check.py
goto selesai

:belum
echo Glyph belum dipasang. Jalankan Install_Glyph.bat dahulu.

:selesai
echo.
pause
