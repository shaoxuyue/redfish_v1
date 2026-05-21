import paramiko
from scp import SCPClient
import os
import time

SERVER_IP = "<目标服务器IP>"
SERVER_USER = "<用户名>"
SERVER_PASS = "<密码>"
DEPLOY_PATH = "/opt/redfish-management"

def deploy():
    print("=" * 60)
    print(f"部署Redfish管理系统到: {SERVER_IP}")
    print("=" * 60)
    
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    client.connect(SERVER_IP, username=SERVER_USER, password=SERVER_PASS, timeout=10)
    
    print("\n[1/6] 创建目录结构...")
    cmd = f"mkdir -p {DEPLOY_PATH}/{{backend/app/{{controllers,services,models,utils}},frontend,logs,data}}"
    stdin, stdout, stderr = client.exec_command(cmd)
    stdout.channel.recv_exit_status()
    print("[OK] 完成")
    
    print("\n[2/6] 上传后端文件...")
    with SCPClient(client.get_transport()) as scp:
        files = [
            ('backend/requirements.txt', f'{DEPLOY_PATH}/backend/'),
            ('backend/config.py', f'{DEPLOY_PATH}/backend/'),
            ('backend/app/__init__.py', f'{DEPLOY_PATH}/backend/app/'),
            ('backend/app/controllers/host_controller.py', f'{DEPLOY_PATH}/backend/app/controllers/'),
            ('backend/app/services/host_service.py', f'{DEPLOY_PATH}/backend/app/services/'),
            ('backend/app/services/redfish_client.py', f'{DEPLOY_PATH}/backend/app/services/'),
            ('backend/app/models/database.py', f'{DEPLOY_PATH}/backend/app/models/'),
            ('backend/app/models/host.py', f'{DEPLOY_PATH}/backend/app/models/'),
            ('backend/app/utils/crypto.py', f'{DEPLOY_PATH}/backend/app/utils/'),
            ('frontend/index.html', f'{DEPLOY_PATH}/frontend/'),
            ('run.py', f'{DEPLOY_PATH}/'),
        ]
        
        for local, remote in files:
            if os.path.exists(local):
                print(f"  上传: {local}")
                scp.put(local, remote)
    print("[OK] 完成")
    
    print("\n[3/6] 安装Python依赖...")
    cmd = f"cd {DEPLOY_PATH} && pip3 install -r backend/requirements.txt -q"
    stdin, stdout, stderr = client.exec_command(cmd, timeout=120)
    exit_status = stdout.channel.recv_exit_status()
    if exit_status == 0:
        print("[OK] 依赖安装成功")
    else:
        print(f"[WARN] 依赖安装可能有问题: {stderr.read().decode()[:100]}")
    
    print("\n[4/6] 停止旧服务...")
    client.exec_command("pkill -f 'python.*run.py' || true")
    client.exec_command("pkill -f 'http.server 8080' || true")
    time.sleep(2)
    print("[OK] 完成")
    
    print("\n[5/6] 启动后端服务...")
    cmd = f"cd {DEPLOY_PATH} && nohup python3 run.py > logs/backend.log 2>&1 &"
    client.exec_command(cmd)
    time.sleep(3)
    print("[OK] 后端启动命令已执行")
    
    print("\n[6/6] 启动前端HTTP服务...")
    cmd = f"cd {DEPLOY_PATH} && nohup python3 -m http.server 8080 > logs/frontend.log 2>&1 &"
    client.exec_command(cmd)
    time.sleep(2)
    print("[OK] 前端启动命令已执行")
    
    print("\n[验证] 检查服务状态...")
    cmd = "ps aux | grep -E 'python.*(run.py|http.server)' | grep -v grep"
    stdin, stdout, stderr = client.exec_command(cmd)
    output = stdout.read().decode()
    print(output if output else "[WARN] 未检测到进程")
    
    cmd = f"curl -s http://localhost:5000/api/hosts 2>&1 || echo 'API未响应'"
    stdin, stdout, stderr = client.exec_command(cmd)
    print(f"API测试: {stdout.read().decode()[:100]}")
    
    client.close()
    
    print("\n" + "=" * 60)
    print("部署完成!")
    print("=" * 60)
    print(f"后端API: http://{SERVER_IP}:5000")
    print(f"前端页面: http://{SERVER_IP}:8080/frontend/")
    print("=" * 60)

if __name__ == '__main__':
    deploy()
