@echo off
cd /d %~dp0
call venv\Scripts\activate
python comparar.py >> log.txt 2>&1
