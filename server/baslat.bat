@echo off
chcp 65001 >nul
title TMS Kalite Merkezi - Sunucu
cd /d "%~dp0"
python tms_sunucu.py --port 8080 %* || py tms_sunucu.py --port 8080 %*
pause
