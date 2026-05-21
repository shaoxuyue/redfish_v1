# Redfish主机管理系统

基于Redfish RESTful API协议的服务器硬件管理系统

## 功能特性

- 通过Redfish API纳管服务器
- 查看主机基本信息（IP、型号、序列号、状态）
- 查看硬件详细信息（CPU、内存、风扇、电源、PCIe、温度、硬盘、网卡）
- 浏览Redfish提供的所有RESTful API功能
- 添加/删除主机管理

## 快速开始

### 1. 安装后端依赖

```bash
pip install -r backend/requirements.txt
```

### 2. 启动后端服务

Windows:
```bash
start_backend.bat
```

或手动启动:
```bash
cd backend
python -m app
```

后端服务将运行在 http://localhost:5000

### 3. 访问前端页面

直接用浏览器打开 `frontend/index.html` 文件

或在项目根目录启动HTTP服务器:
```bash
python -m http.server 8080
```

然后访问 http://localhost:8080/frontend/

## 默认配置

- 后端API地址: http://localhost:5000
- 数据库: SQLite (backend/data/redfish.db)

## 测试服务器

可用测试服务器：

1. **示例计算服务器**
   - 用户名: <用户名>
   - 密码: <密码>
   - 配置: 2颗CPU

2. **示例部署服务器**
   - 用户名: <用户名>
   - 密码: <密码>

## 项目结构

```
h3c-restful-main/
├── backend/                 # 后端代码
│   ├── app/                # Flask应用
│   │   ├── controllers/    # 控制器
│   │   ├── services/       # 业务逻辑
│   │   ├── models/         # 数据模型
│   │   └── utils/          # 工具类
│   ├── data/               # 数据库文件
│   ├── config.py           # 配置文件
│   └── requirements.txt    # Python依赖
├── frontend/               # 前端代码
│   └── index.html          # 单页面应用
├── redfish.pdf             # Redfish协议文档
└── 需求                     # 需求文档
```

## 技术栈

### 后端
- Flask 2.3.3
- Flask-CORS 4.0.0
- requests 2.31.0
- cryptography 41.0.3
- SQLite

### 前端
- Vue.js 3
- Element Plus
- Axios
