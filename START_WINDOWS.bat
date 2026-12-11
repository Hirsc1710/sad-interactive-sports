@echo off
cd /d "%~dp0"
set PORT=8080
py -m pip install -r requirements.txt
if errorlevel 1 goto end
ipconfig
echo SAD Connection 1.5 - Port 8080
echo Bisherige Adresse: http://192.168.178.47:8080 (wenn PC-IP unveraendert)
py server.py
:end
pause
