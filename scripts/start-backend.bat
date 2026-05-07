@echo off
chcp 65001 >nul
title DrawROI Backend
cd /d "%~dp0..\backend\drawroi"
echo Starting Spring Boot...
mvnw.cmd spring-boot:run
