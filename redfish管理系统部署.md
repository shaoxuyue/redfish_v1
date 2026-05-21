# Redfish 设备管理系统 — 完整部署方案

## 一、项目概述

基于 H3C Redfish RESTful API 协议的设备硬件管理系统，支持通过 Redfish/SNMP/IPMI 协议纳管服务器、存储、网络、安全设备。

### 核心功能

| 模块 | 功能 |
|------|------|
| 设备管理 | 添加/删除/批量导入设备，支持 Redfish/SNMP/IPMI 协议 |
| 设备分类 | 主机设备、存储设备、网络设备、安全设备，左侧菜单分类筛选 |
| 设备列表 | IP/类型/协议/型号/序列号/运行状态/开机状态/告警状态，支持排序筛选分页 |
| 系统概览 | 型号/制造商/序列号/BIOS版本/电源状态/处理器概要/内存概要 |
| 健康仪表盘 | 8宫格组件健康状态（处理器/内存/硬盘/PCIe/电源/风扇/温度/主板） |
| 处理器状态 | 名称/制造商/型号/架构/指令集/核心/线程/频率/温度/L1-L3缓存/序列号 |
| 内存状态 | 物理槽位/制造商/部件号/序列号/容量/频率/类型/技术/电压/认证 |
| PCIe设备 | 名称/制造商/型号/部件号/序列号/固件/PCIe通道/芯片/槽位/功率/GPU内存 |
| 物理磁盘 | 位置/制造商/型号/序列号/部件号/固件/介质/协议/容量/速率/寿命/TriMode |
| 网卡状态 | 名称/制造商/型号/MAC/速率/端口数 |
| Redfish API | 设备 API 列表可交互执行，返回 JSON 结果 |
| 告警管理 | 自动检测异常状态并生成告警，告警信息独立展示 |
| 状态刷新 | 一键刷新所有设备运行状态/开机状态/告警状态 |

### 技术栈

| 层 | 技术 |
|----|------|
| 后端框架 | Python Flask 2.3 + Flask-CORS |
| 数据库 | SQLite（自动建表+迁移） |
| 加密 | cryptography（AES 加密存储密码） |
| 前端框架 | Vue 3（CDN 本地化） |
| UI 组件 | Element Plus 2.14（本地化） |
| HTTP 客户端 | Axios（本地化） |

---

## 二、项目结构

```
redfish-management/               # 项目根目录
├── backend/                       # 后端源码
│   ├── app/
│   │   ├── __init__.py           # Flask 应用工厂
│   │   ├── controllers/
│   │   │   └── host_controller.py # REST API 路由
│   │   ├── services/
│   │   │   ├── host_service.py   # 业务逻辑层
│   │   │   └── redfish_client.py # Redfish API 客户端
│   │   ├── models/
│   │   │   ├── host.py           # Host/Alert 数据模型
│   │   │   └── database.py       # SQLite 数据库（自动建表+迁移）
│   │   └── utils/
│   │       └── crypto.py         # AES 密码加密工具
│   ├── data/                     # 数据库文件目录（自动创建）
│   │   └── redfish.db
│   ├── config.py                 # 应用配置
│   └── requirements.txt          # Python 依赖
├── frontend/                     # 前端源码（零依赖，全部本地化）
│   ├── index.html                # 单页面应用（Vue3 + Element Plus）
│   ├── vue.global.js             # Vue 3.5 生产版本（~570KB）
│   ├── element-plus.js           # Element Plus 2.14（~990KB）
│   ├── element-plus.css          # Element Plus 样式（~350KB）
│   └── axios.min.js              # Axios HTTP 客户端（~57KB）
├── run.py                        # 后端启动入口（端口 5001）
├── start_backend.bat             # Windows 后端启动脚本
├── deploy_to_server.py           # Linux 服务器一键部署脚本
├── redfish-management.service    # Systemd 服务配置
├── deploy.sh / deploy_windows.bat # 部署辅助脚本
└── redfish管理系统部署.md          # 本文档
```

---

## 三、Git 仓库准备

### 3.1 初始化仓库

```bash
# 在项目根目录执行
cd redfish-management
git init
git add .
git commit -m "init: Redfish设备管理系统 v2.0"

# 推送到远程仓库
git remote add origin <your-git-url>
git push -u origin main
```

### 3.2 .gitignore 配置

```gitignore
# 数据库文件（含敏感信息）
backend/data/

# Python
__pycache__/
*.pyc
*.pyo
.venv/
venv/

# 日志
logs/
*.log

# IDE
.vscode/
.idea/
.codeartsdoer/

# 系统文件
.DS_Store
Thumbs.db

# 临时文件
*.tmp
debug_*.py
test_*.py
```

---

## 四、快速部署（拉取即用）

### 4.1 Linux 服务器部署（推荐）

```bash
# 1. 克隆项目
git clone <your-git-url> /opt/redfish-management
cd /opt/redfish-management

# 2. 安装 Python 依赖
pip3 install -r backend/requirements.txt

# 3. 启动后端
nohup python3 run.py > logs/backend.log 2>&1 &

# 4. 启动前端 HTTP 服务
nohup python3 -m http.server 8080 --directory frontend > logs/frontend.log 2>&1 &

# 5. 验证
curl http://localhost:5001/api/hosts
curl http://localhost:8080/index.html
```

**访问地址**：`http://<服务器IP>:8080/`

### 4.2 一键部署脚本

项目自带 `deploy_to_server.py`，修改脚本中的服务器信息后执行：

```bash
# 配置部署目标（编辑 deploy_to_server.py）
SERVER_IP = "<目标服务器IP>"
SERVER_USER = "root"
SERVER_PASS = "<密码>"
DEPLOY_PATH = "/opt/redfish-management"

# 执行部署
python3 deploy_to_server.py
```

脚本自动完成：上传文件 → 安装依赖 → 停止旧服务 → 启动后端 → 启动前端 → 验证。

### 4.3 Systemd 服务配置（生产环境）

```ini
# /etc/systemd/system/redfish-backend.service
[Unit]
Description=Redfish Management Backend
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=/opt/redfish-management
ExecStart=/usr/bin/python3 run.py
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

```ini
# /etc/systemd/system/redfish-frontend.service
[Unit]
Description=Redfish Management Frontend
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=/opt/redfish-management/frontend
ExecStart=/usr/bin/python3 -m http.server 8080
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

```bash
systemctl daemon-reload
systemctl enable --now redfish-backend redfish-frontend
```

### 4.4 Windows 部署

```batch
# 1. 安装依赖
pip install -r backend\requirements.txt

# 2. 启动后端
start_backend.bat
# 或: python run.py

# 3. 启动前端
cd frontend
python -m http.server 8080

# 4. 打开浏览器访问
start http://localhost:8080/
```

---

## 五、配置说明

### 5.1 后端配置（backend/config.py）

| 配置项 | 默认值 | 说明 |
|--------|--------|------|
| SECRET_KEY | 内置密钥 | Flask 密钥，生产环境应通过环境变量覆盖 |
| DATABASE_PATH | backend/data/redfish.db | SQLite 数据库路径 |
| ENCRYPTION_KEY | 内置密钥 | 密码加密密钥，生产环境用环境变量覆盖 |

**生产环境安全配置**：

```bash
export SECRET_KEY="$(openssl rand -hex 32)"
export ENCRYPTION_KEY="$(openssl rand -hex 16)"
```

### 5.2 前端 API 地址

修改 `frontend/index.html` 中的 `API_BASE`：

```javascript
const API_BASE = 'http://<服务器IP>:5001';  // 部署时修改为实际后端地址
```

### 5.3 端口说明

| 服务 | 默认端口 | 说明 |
|------|---------|------|
| 后端 API | 5001 | Flask REST API |
| 前端页面 | 8080 | Python HTTP Server |

---

## 六、API 接口文档

### 设备管理

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | /api/hosts | 获取所有设备列表 |
| POST | /api/hosts | 添加设备 |
| DELETE | /api/hosts/{id} | 删除设备 |
| POST | /api/hosts/refresh | 刷新所有设备状态 |

### 设备详情

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | /api/hosts/{id}/hardware | 获取硬件信息（含 healthstate） |
| GET | /api/hosts/{id}/apis | 获取 Redfish API 列表 |
| POST | /api/hosts/{id}/execute-api | 执行指定 Redfish API |

### 工具

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | /api/check-connectivity | 测试设备连通性 |
| GET | /api/alerts | 获取告警列表 |

---

## 七、数据库结构

### hosts 表

| 字段 | 类型 | 说明 |
|------|------|------|
| id | INTEGER PK | 自增主键 |
| ip | VARCHAR(15) UNIQUE | 设备 IP 地址 |
| username | VARCHAR(100) | 登录用户名 |
| password | VARCHAR(255) | 加密后的密码 |
| model | VARCHAR(255) | 设备型号 |
| serial_number | VARCHAR(100) | 序列号 |
| status | VARCHAR(20) | 运行状态（在线/离线） |
| device_type | VARCHAR(50) | 设备类型 |
| protocol | VARCHAR(20) | 管理协议（redfish/snmp/ipmi） |
| alarm_status | VARCHAR(20) | 告警状态（正常/告警） |
| power_state | VARCHAR(20) | 开机状态（On/Off） |
| created_at | TIMESTAMP | 创建时间 |
| updated_at | TIMESTAMP | 更新时间 |

### alerts 表

| 字段 | 类型 | 说明 |
|------|------|------|
| id | INTEGER PK | 自增主键 |
| host_id | INTEGER FK | 关联设备 ID |
| host_ip | VARCHAR(15) | 设备 IP |
| device_type | VARCHAR(50) | 设备类型 |
| alarm_type | VARCHAR(50) | 告警类型 |
| alarm_content | TEXT | 告警内容 |
| severity | VARCHAR(20) | 严重程度（warning/critical） |
| created_at | TIMESTAMP | 告警时间 |

---

## 八、前后端分离架构

```
┌─────────────────────────────────────────────────┐
│                    浏览器                        │
│  http://<服务器>:8080/index.html                 │
│  (Vue 3 + Element Plus 单页应用)                  │
└──────────────┬──────────────────────────────────┘
               │ HTTP (Axios)
               │ CORS: Access-Control-Allow-Origin
               ▼
┌─────────────────────────────────────────────────┐
│            Flask 后端 (端口 5001)                 │
│  host_controller.py → host_service.py            │
└──────────────┬──────────────────────────────────┘
               │ Redfish REST API (HTTPS 443)
               │ 基本认证 (Basic Auth)
               ▼
┌─────────────────────────────────────────────────┐
│      H3C HDM / Redfish 服务器 (被管理设备)        │
│  /redfish/v1/Systems | Chassis | Managers ...   │
└─────────────────────────────────────────────────┘
```

---

## 九、维护操作

### 查看日志

```bash
# 后端日志
tail -f /opt/redfish-management/logs/backend.log

# 前端日志
tail -f /opt/redfish-management/logs/frontend.log
```

### 重启服务

```bash
# 杀掉旧进程
pkill -f "python.*run.py"
pkill -f "http.server 8080"

# 重新启动
cd /opt/redfish-management
nohup python3 run.py > logs/backend.log 2>&1 &
nohup python3 -m http.server 8080 --directory frontend > logs/frontend.log 2>&1 &
```

### 数据库备份

```bash
cp /opt/redfish-management/backend/data/redfish.db /backup/redfish_$(date +%Y%m%d).db
```

### 前端资源更新

前端 JS/CSS 文件已本地化在 `frontend/` 目录，不依赖外部 CDN。如需更新版本：

```bash
# 下载新版本
curl -L -o frontend/vue.global.js https://unpkg.com/vue@3/dist/vue.global.prod.js
curl -L -o frontend/element-plus.js https://unpkg.com/element-plus/dist/index.full.min.js
curl -L -o frontend/element-plus.css https://unpkg.com/element-plus/dist/index.css
curl -L -o frontend/axios.min.js https://unpkg.com/axios/dist/axios.min.js
```

---

## 十、已知测试设备

| IP | 型号 | 用户名/密码 | 备注 |
|----|------|------------|------|
| <设备IP> | <设备型号> | <用户名>/<密码> | 计算服务器 |
| <设备IP> | <设备型号> | <用户名>/<密码> | 存储阵列 |
| <部署服务器IP> | 部署服务器 | <用户名>/<密码> | 后端部署 |
