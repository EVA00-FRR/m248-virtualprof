@echo off
cd /d "%~dp0"
echo Installation des dependances (premiere fois seulement)...
python -m pip install --user -q -r requirements.txt
echo.
echo VirtualProf demarre sur http://localhost:8000  (Ctrl+C pour arreter)
start "" http://localhost:8000
python server.py
pause
