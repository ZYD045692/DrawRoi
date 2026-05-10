#!/bin/bash

#返回上目录
cd ~

cd /DrawRoi

echo "强制同步远程代码..."
git fetch origin
git reset --hard origin/main

echo "代码更新完成"

echo "设置文件权限..."
chmod a+r ./*
chmod +x deploy.sh

echo "重载 Nginx 配置..."
docker exec drawroi-nginx-1 nginx -s reload

echo "全部完成！代码已更新 + Nginx 已重启"

# 执行docker-compose.yml