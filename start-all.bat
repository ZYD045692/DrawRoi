@echo off
cd /d "%~dp0"

echo ==========================================
echo    DrawROI - Start All Services
echo ==========================================
echo.
echo   Model:  http://localhost:5000
echo   API:    http://localhost:8080
echo   User:   http://localhost:5173
echo   Admin:  http://localhost:5174
echo.

start "Model" /d model .venv\Scripts\python.exe api.py
start "Backend" /d backend mvnw.cmd spring-boot:run
start "User" /d renderer npm run dev
start "Admin" /d rendererAdmin npm run dev

echo Services started in separate windows.
pause
