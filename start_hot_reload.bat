@echo off
echo ========================================
echo  TikTok Ball Simulator - Hot Reload
echo ========================================
echo.
echo Demarrage de la surveillance automatique...
echo Modifiez n'importe quel fichier .py pour voir le rechargement!
echo Appuyez sur Ctrl+C pour arreter.
echo.

cd /d "%~dp0"
"D:/Dossiers/Jeux et programmes/Tiktok/.venv/Scripts/python.exe" hot_reload.py

pause