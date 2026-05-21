@echo off
set SERVER_IP=<服务器IP>
set SERVER_USER=<用户名>
set SERVER_PASS=<密码>
set DEPLOY_PATH=/opt/redfish-management

echo ========================================
echo 远程部署到 %SERVER_IP%
echo ========================================

echo 请确保已安装ssh工具和scp工具
echo.
echo 手动部署步骤：
echo.
echo 1. 在远程服务器创建目录:
echo    ssh %SERVER_USER%@%SERVER_IP% "mkdir -p %DEPLOY_PATH%"
echo.
echo 2. 上传项目文件:
echo    scp -r backend %SERVER_USER%@%SERVER_IP%:%DEPLOY_PATH%/
echo    scp -r frontend %SERVER_USER%@%SERVER_IP%:%DEPLOY_PATH%/
echo    scp run.py config.py README.md %SERVER_USER%@%SERVER_IP%:%DEPLOY_PATH%/
echo.
echo 3. 在远程服务器执行:
echo    ssh %SERVER_USER%@%SERVER_IP%
echo    cd %DEPLOY_PATH%
echo    pip3 install -r backend/requirements.txt
echo    python3 run.py ^&  (启动后端)
echo    python3 -m http.server 8080 ^&  (启动前端HTTP服务)
echo.
echo ========================================
echo 服务地址:
echo 后端API: http://%SERVER_IP%:5000
echo 前端页面: http://%SERVER_IP%:8080/frontend/
echo ========================================

pause
