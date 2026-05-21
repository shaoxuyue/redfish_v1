# 远程部署指南

## 方法一：自动部署（推荐）

```bash
# 先修改 deploy_to_server.py 中的服务器连接信息
python deploy_to_server.py
```

## 方法二：手动部署

### 1. 连接服务器

```bash
ssh <用户名>@<服务器IP>
```

### 2. 创建目录

```bash
mkdir -p /opt/redfish-management/{backend/app/{controllers,services,models,utils},frontend,logs,data}
```

### 3. 上传文件

Windows:
```bash
pscp -r backend <用户名>@<服务器IP>:/opt/redfish-management/
pscp -r frontend <用户名>@<服务器IP>:/opt/redfish-management/
pscp run.py <用户名>@<服务器IP>:/opt/redfish-management/
```

Linux/Mac:
```bash
scp -r backend <用户名>@<服务器IP>:/opt/redfish-management/
scp -r frontend <用户名>@<服务器IP>:/opt/redfish-management/
scp run.py <用户名>@<服务器IP>:/opt/redfish-management/
```

### 4. 安装依赖并启动

```bash
cd /opt/redfish-management
pip3 install -r backend/requirements.txt
nohup python3 run.py > logs/backend.log 2>&1 &
nohup python3 -m http.server 8080 --directory frontend > logs/frontend.log 2>&1 &
```

### 5. 访问

- **前端页面**: http://<服务器IP>:8080/
- **后端API**: http://<服务器IP>:5001
- **API文档**: http://<服务器IP>:5001/api/hosts
