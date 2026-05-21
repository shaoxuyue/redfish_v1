#!/bin/bash

echo "========================================"
echo "Redfish管理系统部署脚本"
echo "========================================"

echo "1. 安装Python依赖..."
pip3 install -r requirements.txt

echo "2. 创建数据目录..."
mkdir -p data

echo "3. 初始化数据库..."
python3 -c "from app.models.database import Database; from config import Config; Database(Config.DATABASE_PATH)"

echo "4. 配置防火墙..."
firewall-cmd --permanent --add-port=5000/tcp 2>/dev/null || true
firewall-cmd --reload 2>/dev/null || true

echo "5. 启动服务..."
nohup python3 run.py > logs/app.log 2>&1 &

echo "========================================"
echo "部署完成！"
echo "服务地址: http://<服务器IP>:5000"
echo "前端页面: http://<服务器IP>:8080/frontend/"
echo "========================================"
