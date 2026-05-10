#!/bin/bash

cd ~/DrawRoi || exit 1

echo "强制同步远程代码..."
git fetch origin
git reset --hard origin/main

echo "代码更新完成"

echo "设置文件权限..."
chmod a+r ./*
chmod +x deploy.sh

echo "重启 Nginx 容器（重建以刷新文件挂载）..."
docker compose up -d --force-recreate nginx

echo "全部完成！代码已更新 + Nginx 已重启"

# 执行docker-compose.yml