import paramiko
from scp import SCPClient
import os
import sys
import time

SERVER_IP = "<目标服务器IP>"
SERVER_USER = "<用户名>"
SERVER_PASS = "<密码>"
DEPLOY_PATH = "/opt/redfish-management"

def create_ssh_client():
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    client.connect(SERVER_IP, username=SERVER_USER, password=SERVER_PASS)
    return client

def execute_command(client, command):
    stdin, stdout, stderr = client.exec_command(command)
    exit_status = stdout.channel.recv_exit_status()
    output = stdout.read().decode()
    error = stderr.read().decode()
    return exit_status, output, error

def deploy():
    print("=" * 60)
    print("Redfish管理系统远程部署")
    print(f"目标服务器: {SERVER_IP}")
    print("=" * 60)
    
    try:
        print("\n[1/7] 连接服务器...")
        client = create_ssh_client()
        print("[OK] 连接成功")
        
        print(f"\n[2/7] 创建部署目录 {DEPLOY_PATH}...")
        execute_command(client, f"mkdir -p {DEPLOY_PATH}/backend/app/controllers")
        execute_command(client, f"mkdir -p {DEPLOY_PATH}/backend/app/services")
        execute_command(client, f"mkdir -p {DEPLOY_PATH}/backend/app/models")
        execute_command(client, f"mkdir -p {DEPLOY_PATH}/backend/app/utils")
        execute_command(client, f"mkdir -p {DEPLOY_PATH}/backend/data")
        execute_command(client, f"mkdir -p {DEPLOY_PATH}/frontend")
        execute_command(client, f"mkdir -p {DEPLOY_PATH}/logs")
        print("[OK] 目录创建成功")
        
        print("\n[3/7] 上传项目文件...")
        with SCPClient(client.get_transport()) as scp:
            backend_files = [
                'backend/requirements.txt',
                'backend/config.py',
                'backend/app/__init__.py',
                'backend/app/controllers/host_controller.py',
                'backend/app/services/host_service.py',
                'backend/app/services/redfish_client.py',
                'backend/app/models/database.py',
                'backend/app/models/host.py',
                'backend/app/utils/crypto.py',
            ]
            
            for local_file in backend_files:
                if os.path.exists(local_file):
                    remote_file = local_file.replace('\\', '/')
                    print(f"  上传: {local_file}")
                    scp.put(local_file, f"{DEPLOY_PATH}/{remote_file}")
            
            print(f"  上传: frontend/index.html")
            scp.put('frontend/index.html', f"{DEPLOY_PATH}/frontend/index.html")
            
            print(f"  上传: run.py")
            scp.put('run.py', f"{DEPLOY_PATH}/run.py")
            
        print("[OK] 文件上传成功")
        
        print("\n[4/7] 安装Python依赖...")
        status, output, error = execute_command(client, 
            f"cd {DEPLOY_PATH} && pip3 install -r backend/requirements.txt")
        if status == 0:
            print("[OK] 依赖安装成功")
        else:
            print(f"[WARN] 依赖安装警告: {error}")
        
        print("\n[5/7] 停止旧服务...")
        execute_command(client, "pkill -f 'python.*run.py' || true")
        execute_command(client, "pkill -f 'http.server 8080' || true")
        time.sleep(2)
        print("[OK] 旧服务已停止")
        
        print("\n[6/7] 启动后端服务...")
        execute_command(client, 
            f"cd {DEPLOY_PATH} && nohup python3 run.py > logs/backend.log 2>&1 &")
        time.sleep(3)
        print("[OK] 后端服务已启动")
        
        print("\n[7/7] 启动前端HTTP服务...")
        execute_command(client, 
            f"cd {DEPLOY_PATH} && nohup python3 -m http.server 8080 > logs/frontend.log 2>&1 &")
        time.sleep(2)
        print("[OK] 前端服务已启动")
        
        print("\n" + "=" * 60)
        print("[OK] 部署完成！")
        print("=" * 60)
        print(f"后端API地址: http://{SERVER_IP}:5000")
        print(f"前端页面地址: http://{SERVER_IP}:8080/frontend/")
        print("=" * 60)
        
        print("\n验证服务状态...")
        status, output, error = execute_command(client, 
            f"curl -s http://localhost:5000/api/hosts || echo '后端API未响应'")
        print(f"后端状态: {output.strip()}")
        
        client.close()
        
    except Exception as e:
        print(f"\n[ERROR] 部署失败: {str(e)}")
        sys.exit(1)

if __name__ == '__main__':
    deploy()
