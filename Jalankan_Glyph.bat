@echo off
chcp 65001 >nul
cd /d "%~dp0"
if exist ".venv\Scripts\pythonw.exe" goto venv
if exist ".glyph_python.txt" goto terbatas
goto belum

:venv
start "" ".venv\Scripts\pythonw.exe" "Glyph.pyw"
goto selesai

:terbatas
set /p PYW=<".glyph_python.txt"
if not exist "%PYW%" goto belum
start "" "%PYW%" "Glyph.pyw"
goto selesai

:belum
echo Glyph belum dipasang. Jalankan Install_Glyph.bat dahulu
echo (di komputer yang dibatasi / desktop cloud: Install_Glyph_Terbatas.bat).
pause

:selesai
