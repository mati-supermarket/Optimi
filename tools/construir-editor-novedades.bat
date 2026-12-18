@echo off
cd /d "%~dp0"
python -m pip show pyinstaller >nul 2>nul
if errorlevel 1 (
  python -m pip install pyinstaller
)
python -m pip show pillow >nul 2>nul
if errorlevel 1 (
  python -m pip install pillow
)
pyinstaller --noconsole --onefile --name EditorNovedadesOptimi news_editor.py
echo.
echo Ejecutable generado en tools\dist\EditorNovedadesOptimi.exe
pause
