@echo off
cd /d "%~dp0"
python site\tools\serve.py 8090 --open
pause
