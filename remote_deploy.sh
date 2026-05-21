#!/bin/bash

SERVER_IP="<目标服务器IP>"
SERVER_USER="<用户名>"
SERVER_PASS="<密码>"
DEPLOY_PATH="/opt/redfish-management"

echo "========================================"
echo "远程部署到 $SERVER_IP"
echo "========================================"

echo "1. 创建远程目录..."
sshpass -p "$SERVER_PASS" ssh -o StrictHostKeyChecking=no $SERVER_USER@$SERVER_IP "mkdir -p $DEPLOY_PATH/logs"

echo "2. 上传后端文件..."
sshpass -p "$SERVER_PASS" scp -r backend/* $SERVER_USER@$SERVER_IP:$DEPLOY_PATH/backend/

echo "3. 上传前端文件..."
sshpass -p "$SERVER_PASS" scp -r frontend $SERVER_USER@$SERVER_IP:$DEPLOY_PATH/

echo "4. 上传配置文件..."
sshpass -p "$SERVER_PASS" scp run.py config.py README.md $SERVER_USER@$SERVER_IP:$DEPLOY_PATH/
sshpass -p "$SERVER_PASS" scp backend/requirements.txt $SERVER_USER@$SERVER_IP:$DEPLOY_PATH/

echo "5. 执行部署脚本..."
sshpass -p "$SERVER_PASS" scp deploy.sh $SERVER_USER@$SERVER_IP:$DEPLOY_PATH/
sshpass -p "$SERVER_PASS" ssh $SERVER_USER@$SERVER_IP "cd $DEPLOY_PATH && chmod +x deploy.sh && ./deploy.sh"

echo "6. 启动HTTP服务器提供前端访问..."
sshpass -p "$SERVER_PASS" ssh $SERVER_USER@$SERVER_IP "cd $DEPLOY_PATH && nohup python3 -m http.server 8080 > logs/http.log 2>&1 &"

echo "========================================"
echo "部署完成！"
echo "后端API: http://$SERVER_IP:5000"
echo "前端页面: http://$SERVER_IP:8080/frontend/"
echo "========================================"
