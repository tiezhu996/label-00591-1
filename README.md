# 仓储管理系统

中小型企业仓库管理平台，支持仓库基础信息设置、物料管理、入库/出库操作、库存查询及统计报表等功能。

## 1 How to Run

### 方式一：Docker 一键启动（推荐）

```bash
# 进入项目目录
cd label-00591

# 构建并启动所有服务
docker-compose up --build -d

# 查看服务状态
docker-compose ps

# 查看日志
docker-compose logs -f
```

### 方式二：本地开发环境

#### 后端启动

```bash
# 进入后端目录
cd backend

# 创建虚拟环境
python -m venv venv

# 激活虚拟环境 (Windows)
venv\Scripts\activate

# 激活虚拟环境 (Linux/Mac)
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

# 初始化数据库
python init_db.py

# 启动服务
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

#### 前端启动

```bash
# 进入前端目录
cd frontend

# 安装 pnpm（如果没有）
npm install -g pnpm

# 配置镜像
pnpm config set registry https://registry.npmmirror.com

# 安装依赖
pnpm install

# 启动开发服务器
pnpm dev
```

### 方式三：Visual Studio 2026 运行

1. 确保已安装 **Visual Studio 2026** 以及 **Python 开发工作负载**。
2. 双击根目录下的 `WarehouseSystem.sln` 文件打开解决方案。
3. 在右侧“解决方案资源管理器”中，右键点击 `WarehouseBackend` 项目，选择 **“设为启动项目”**。
4. 确保 Python 环境已正确检测到 `backend/venv`。
5. 点击上方启动按钮 (绿色播放键) 运行后端服务。
6. 前端服务仍建议使用终端运行，或在 VS 终端中运行 `cd frontend && pnpm dev`。

## 2 Services

| 服务     | 地址                            | 说明           |
| -------- | ------------------------------- | -------------- |
| 前端     | http://localhost:8081           | Vue 3 管理界面 |
| 后端 API | http://localhost:8000           | FastAPI 服务   |
| API 文档 | http://localhost:8000/api/docs  | Swagger UI     |
| API 文档 | http://localhost:8000/api/redoc | ReDoc          |

## 3 测试账号

| 角色     | 用户名 | 密码   |
| -------- | ------ | ------ |
| 管理员   | admin  | 123456 |
| 普通用户 | user   | 123456 |

## 4 题目内容

设计一个仓储管理系统，功能要求：软件用户为中小型企业仓库管理人员。主要功能包括：软件能进行仓库基本信息的设置，如物料基本信息（物资编号、名称、规格、计量单位等）、仓库名等信息。软件能进行各种物资的入库、出库操作，库存物资的数量、金额同步更新。软件能对物资编号、名称、规格、时间等条件对入库、出库、库存等信息进行组合查询。软件能自动生成仓库统计月报表，包括月入库汇总、月出库汇总、当前库存等信息。软件有用户管理、基础数据维护等功能。设计时应根据需求分析的具体情况扩充功能。完成之后帮我连接数据库，我需要使用Visual Studio2026运行

## 5 技术栈

### 前端

- Vue 3 + Vite
- Tailwind CSS
- Pinia (状态管理)
- Axios (HTTP 请求)
- Vue Router

### 后端

- Python FastAPI
- SQLAlchemy (ORM)
- Pydantic (数据验证)
- python-jose (JWT 认证)
- passlib (密码加密)
- SQLite (数据库)

## 6 项目结构

```
label-00591/
├── backend/                 # 后端服务
│   ├── app/
│   │   ├── models/         # 数据模型
│   │   ├── schemas/        # Pydantic 模式
│   │   ├── routers/        # API 路由
│   │   ├── services/       # 业务逻辑
│   │   ├── utils/          # 工具函数
│   │   ├── config.py       # 配置
│   │   ├── database.py     # 数据库
│   │   └── main.py         # 入口
│   ├── init_db.py          # 数据库初始化
│   ├── requirements.txt    # Python 依赖
│   └── Dockerfile
├── frontend/               # 前端服务
│   ├── src/
│   │   ├── views/          # 页面组件
│   │   ├── stores/         # 状态管理
│   │   ├── api/            # API 接口
│   │   └── router/         # 路由配置
│   ├── package.json        # Node 依赖
│   └── Dockerfile
├── docker-compose.yml      # Docker 编排
├── .gitignore
└── README.md
```

## 7 功能模块

1. **系统首页** - 仪表盘统计数据展示
2. **仓库管理** - 仓库信息 CRUD
3. **物料分类** - 物料分类 CRUD
4. **计量单位** - 计量单位 CRUD
5. **物料管理** - 物料信息 CRUD + 组合查询
6. **入库管理** - 入库单录入、查询、明细
7. **出库管理** - 出库单录入、查询、明细
8. **库存查询** - 库存列表、预警
9. **统计报表** - 月度入库/出库/库存汇总报表
10. **用户管理** - 用户 CRUD（管理员专属）

## 8 API 接口

所有 API 均需要 JWT Token 认证（登录接口除外）。

- `POST /api/auth/login` - 用户登录
- `GET /api/auth/me` - 获取当前用户
- `GET/POST/PUT/DELETE /api/users` - 用户管理
- `GET/POST/PUT/DELETE /api/warehouses` - 仓库管理
- `GET/POST/PUT/DELETE /api/categories` - 分类管理
- `GET/POST/PUT/DELETE /api/units` - 单位管理
- `GET/POST/PUT/DELETE /api/materials` - 物料管理
- `GET /api/stocks` - 库存查询
- `GET/POST /api/stock-in` - 入库管理
- `GET/POST /api/stock-out` - 出库管理
- `GET /api/reports/dashboard` - 仪表盘统计
- `GET /api/reports/monthly` - 月度报表
