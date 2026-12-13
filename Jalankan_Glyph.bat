@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\pythonw.exe" goto belum
start "" ".venv\Scripts\pythonw.exe" "Glyph.pyw"
goto selesai

:belum
echo Glyph belum dipasang. Jalankan Install_Glyph.bat dahulu.
pause

:selesai
