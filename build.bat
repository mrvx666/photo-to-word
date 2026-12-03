@echo off
call .venv\Scripts\activate.bat
pyinstaller --noconfirm --clean PhotoToWord.spec
echo Build complete: dist\PhotoToWord\PhotoToWord.exe
