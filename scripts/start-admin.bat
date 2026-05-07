@echo off
chcp 65001 >nul
title DrawROI Admin
cd /d "%~dp0..\rendererAdmin"
echo Starting Admin Frontend...
npm run dev
