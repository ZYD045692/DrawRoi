#!/bin/bash

#返回上目录
cd ~

cd /DrawRoi

echo "git pull 并捕获输出"
output=$(git pull 2>&1)

if echo "$output" | grep -q "Already up to date"; then
    echo "代码已是最新，无需更新，退出脚本"
    exit 0
fi

echo "$output"
echo "代码更新完成"

echo "设置文件权限..."
chmod a+r ./*

echo "重载 Nginx 配置..."
docker exec nginx nginx -s reload

echo "全部完成！代码已更新 + Nginx 已重启"

# 执行docker-compose.yml