@echo off
chcp 65001 >nul
title DrawROI User
cd /d "%~dp0..\renderer"
echo Starting User Frontend...
npm run dev
