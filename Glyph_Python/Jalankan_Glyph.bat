@echo off
cd /d "%~dp0"
if exist ".venv\Scripts\pythonw.exe" goto venv
if exist ".glyph_python" goto user
goto belum

:venv
start "" ".venv\Scripts\pythonw.exe" "Glyph.pyw"
goto selesai

:user
set /p PYW=<".glyph_python"
start "" "%PYW%" "Glyph.pyw"
goto selesai

:belum
echo Glyph belum dipasang. Jalankan Install_Glyph.bat dahulu.
pause

:selesai
