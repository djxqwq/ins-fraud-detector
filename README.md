# 医疗保险理赔智能风控系统

> 基于 XGBoost + 大语言模型的双 AI 智能理赔风控系统，实现理赔案件自动化风险识别、人工复核、数据可视化全流程管理。

## 项目简介

随着健康保险业务规模持续扩张，保险欺诈问题日益突出。本项目打造 **B/S 架构的医疗保险理赔智能风控系统**，将训练好的机器学习模型作为核心风控引擎，搭配大模型做智能辅助分析，实现理赔案件自动化风险识别、人工复核、数据可视化全流程管理。

### 核心功能

- **智能风控预测**：基于 XGBoost 模型实现四级风险分级（正常/低/中/高风险）
- **AI 智能分析**：接入通义千问大模型，自动生成风险分析报告和复核建议
- **案件全流程管理**：案件录入、批量导入、智能预测、人工审核、结果归档
- **数据可视化**：多维统计图表，实时展示风控数据
- **权限管理**：三级角色权限管控（审核员/风控管理员/系统管理员）

### 技术栈

| 层级 | 技术 |
|------|------|
| 前端 | Vue 3 + Element Plus + ECharts + Vite |
| 后端 | Python Flask + SQLAlchemy |
| 数据库 | SQLite |
| AI 模型 | XGBoost + 通义千问 API |

---

## 快速开始

### 环境要求

- Python 3.8+
- Node.js 16+
- npm 或 yarn

### 安装步骤

#### 1. 克隆项目

```bash
git clone <repository-url>
cd 模型预测
```

#### 2. 后端部署

```bash
# 进入后端目录
cd backend

# 创建虚拟环境（推荐）
python -m venv venv
# Windows 激活虚拟环境
venv\Scripts\activate
# Linux/Mac 激活虚拟环境
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt

# 启动后端服务
python run.py
```

后端服务默认运行在 `http://localhost:5000`

#### 3. 前端部署

```bash
# 进入前端目录
cd frontend

# 安装依赖
npm install

# 启动开发服务器
npm run dev
```

前端服务默认运行在 `http://localhost:3000`

#### 4. 访问系统

打开浏览器访问 `http://localhost:3000`

**默认管理员账号：**
- 用户名：`admin`
- 密码：`admin123`

---

## Docker 部署

### 使用 Docker Compose 一键部署

```bash
# 构建并启动所有服务
docker-compose up -d

# 查看服务状态
docker-compose ps

# 查看日志
docker-compose logs -f

# 停止服务
docker-compose down
```

启动后访问 `http://localhost:3000`

### 单独构建镜像

```bash
# 构建后端镜像
docker build -f backend/Dockerfile -t ins-fraud-backend .

# 构建前端镜像
docker build -f frontend/Dockerfile -t ins-fraud-frontend .

# 运行后端容器
docker run -d -p 5000:5000 --name backend ins-fraud-backend

# 运行前端容器
docker run -d -p 3000:80 --name frontend ins-fraud-frontend
```

---

## 项目结构

```
模型预测/
├── backend/                # 后端服务
│   ├── app/
│   │   ├── models/        # 数据模型
│   │   ├── routes/        # API 路由
│   │   ├── services/      # 业务逻辑
│   │   └── utils/         # 工具函数
│   ├── requirements.txt   # Python 依赖
│   └── run.py            # 启动文件
── frontend/              # 前端服务
│   ├── src/
│   │   ├── api/          # API 接口
│   │   ├── views/        # 页面组件
│   │   ├── router/       # 路由配置
│   │   └── store/        # 状态管理
│   └── package.json
├── docker-compose.yml     # Docker 编排文件
├── 模型.pkl              # XGBoost 模型文件
└── test.xlsx             # 测试数据文件
```

---

## 系统功能

### 用户角色

| 角色 | 权限 |
|------|------|
| 理赔审核员 | 案件录入、查看、人工复核 |
| 风控管理员 | 全量案件查看、数据大屏、报表导出 |
| 系统管理员 | 账号管理、系统配置、模型管理、日志查看 |

### 核心模块

1. **案件管理**：单条录入、批量导入、多条件筛选、状态流转
2. **智能风控预测**：自动模型推理、四级风险分级、特征重要性可视化
3. **人工审核审批**：待复核专区、复核工作台、AI 辅助建议
4. **数据可视化**：风控数据大屏、多维统计图表、报表导出
5. **系统配置**：模型管理、参数配置、操作日志

---

## API 接口

### 用户认证

- `POST /api/user/login` - 用户登录
- `POST /api/user/register` - 用户注册
- `GET /api/user/info` - 获取用户信息

### 案件管理

- `GET /api/case/list` - 案件列表
- `POST /api/case/add` - 新增案件
- `POST /api/case/import` - 批量导入
- `DELETE /api/case/delete` - 删除案件

### 风控预测

- `POST /api/predict/single` - 单条预测
- `POST /api/predict/batch` - 批量预测
- `GET /api/predict/feature-importance` - 特征重要性

### AI 功能

- `POST /api/ai/report` - 生成 AI 分析报告
- `POST /api/ai/review-suggestion` - AI 复核建议
- `POST /api/ai/data-analysis` - 数据分析

---

## 配置说明

### AI 模型配置

编辑 `backend/app/utils/ai_client.py`：

```python
API_KEY = "your-api-key"
API_URL = "https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions"
MODEL_NAME = "qwen3.5-flash"
```

### 系统参数

在系统配置页面可调整：
- 低风险阈值（默认 0.2）
- 中风险阈值（默认 0.5）
- 高风险阈值（默认 0.8）
- 文件上传大小限制
- 预警欺诈率阈值

---

## 常见问题

### 1. 后端启动失败

```bash
# 检查 Python 版本
python --version

# 重新安装依赖
pip install -r requirements.txt --force-reinstall
```

### 2. 前端页面空白

```bash
# 清除缓存重新安装
rm -rf node_modules
npm install
```

### 3. 数据库文件不存在

系统首次启动时会自动创建 `backend/data.db` 文件，无需手动创建。

### 4. AI 功能不可用

检查 `backend/app/utils/ai_client.py` 中的 API Key 是否正确配置。

---

## 项目演示

### 系统截图

（待添加）

### 演示视频

（待添加）

---

## 开发团队

本项目为《人工智能实践 - 数字经济应用实践》课程综合实践项目。

---

## 许可证

MIT License

---

## 联系方式

如有问题，请提交 Issue 或联系项目维护者。
