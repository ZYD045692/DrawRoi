@echo off
chcp 65001 >nul
title DrawROI Model
cd /d "%~dp0..\model"
echo Starting Flask Model Service...
.venv\Scripts\python.exe api.py
