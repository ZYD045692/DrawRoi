@echo off
chcp 65001 >nul
echo ==========================================
echo    DrawROI Full Stack Launcher
echo ==========================================
echo.

set "ROOT=%~dp0"
set "ROOT=%ROOT:~0,-1%"

echo [1/4] Starting Model Service (Flask) ...
start "DrawROI Model" /d "%ROOT%" scripts\start-model.bat

echo [2/4] Starting Backend (Spring Boot) ...
start "DrawROI Backend" /d "%ROOT%" scripts\start-backend.bat

echo [3/4] Starting User Frontend (Vite) ...
start "DrawROI User" /d "%ROOT%" scripts\start-frontend.bat

echo [4/4] Starting Admin Frontend (Vite) ...
start "DrawROI Admin" /d "%ROOT%" scripts\start-admin.bat

echo.
echo ==========================================
echo    All services started in new windows
echo ==========================================
echo.
echo Service URLs:
echo   - Model:  http://localhost:5000
echo   - API:    http://localhost:8080
echo   - User:   http://localhost:5173
echo   - Admin:  http://localhost:5174
echo.
pause >nul
