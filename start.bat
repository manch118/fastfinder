@echo off
chcp 65001 > nul
echo ========================================
echo  Telegram Job Vacancy Parser v2.0
echo ========================================
echo.
echo Checking Python...
python --version
echo.
echo Starting parser...
echo.
python main.py
pause
