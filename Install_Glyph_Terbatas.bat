@echo off
rem Untuk komputer yang dibatasi / desktop cloud: pasang TANPA .venv (pip --user) memakai Python yang ada.
call "%~dp0Install_Glyph.bat" --no-venv %*
