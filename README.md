# 医疗保险理赔智能风控系统

> 基于 XGBoost + 大语言模型的智能理赔风控系统，实现案件自动化风险识别、人工复核、数据可视化全流程管理。

## 项目简介

本项目是一个 **B/S 架构的医疗保险理赔智能风控系统**，将 XGBoost 机器学习模型作为核心风控引擎，结合通义千问大语言模型进行智能辅助分析，覆盖理赔案件从录入、预测、复核到归档的全流程管理。

### 核心特性

- **智能风控预测**：XGBoost 模型四级风险分级（正常 / 低风险 / 中风险 / 高风险），支持单条及批量预测
- **AI 智能辅助**：接入通义千问，自动生成风险分析报告、复核建议及数据趋势解读
- **案件全流程管理**：单条录入、Excel 批量导入、智能预测、人工审核、结果归档
- **数据可视化大屏**：风控数据大屏 + 多维度统计图表（年龄分布、医院对比、趋势分析）
- **三级权限管控**：审核员 / 风控管理员 / 系统管理员，路由级权限控制
- **系统配置管理**：模型版本管理、风险阈值调整、操作日志实时监控

---

## 技术栈

| 层级 | 技术选型 |
|------|----------|
| 前端框架 | Vue 3 (Composition API) + Vite |
| UI 组件库 | Element Plus |
| 图表可视化 | ECharts 5 |
| 状态管理 | Pinia |
| 后端框架 | Python Flask + Blueprint 模块化 |
| ORM | SQLAlchemy |
| 数据库 | SQLite |
| 认证 | JWT Token |
| 机器学习 | XGBoost (scikit-learn pipeline) |
| AI 模型 | 通义千问 (DashScope API) |

---

## 项目结构

```
模型预测/
├── backend/                    # Flask 后端
│   ├── app/
│   │   ├── models/            # 数据模型 (CaseInfo, RiskResult, UserInfo, OperationLog 等)
│   │   ├── routes/            # API 路由
│   │   │   ├── case.py        # 案件管理 CRUD / 批量操作 / 导入导出
│   │   │   ├── predict.py     # 智能预测 (单条 / 批量)
│   │   │   ├── review.py      # 人工审核审批
│   │   │   ├── ai.py          # AI 分析 (报告 / 建议 / 数据解读)
│   │   │   ├── stats.py       # 统计数据
│   │   │   ├── system.py      # 系统配置 / 模型管理 / 操作日志
│   │   │   └── user.py        # 用户认证与权限管理
│   │   ├── services/
│   │   │   └── model_service.py  # XGBoost 模型加载与推理
│   │   ├── utils/
│   │   │   ├── ai_client.py   # 通义千问 API 封装
│   │   │   ├── auth.py        # JWT 认证装饰器
│   │   │   └── log.py         # 操作日志记录
│   │   └── __init__.py        # Flask 工厂函数
│   ├── Dockerfile
│   ├── requirements.txt
│   └── run.py                 # 启动入口
├── frontend/                   # Vue 3 前端
│   ├── src/
│   │   ├── api/               # Axios 封装 + API 接口定义
│   │   ├── chartConfig/       # ECharts 图表配置
│   │   ├── router/            # 路由配置 + 路由守卫
│   │   ├── store/             # Pinia 状态管理
│   │   ├── styles/            # 全局深色科技风主题
│   │   └── views/             # 页面组件
│   │       ├── Dashboard.vue   # 风控数据大屏
│   │       ├── Cases.vue       # 案件管理
│   │       ├── Predict.vue     # 智能风控预测
│   │       ├── Review.vue      # 人工审核审批
│   │       ├── Visualization.vue # 数据可视化
│   │       ├── Users.vue       # 用户管理
│   │       ├── Settings.vue    # 系统配置
│   │       ├── Login.vue       # 登录页
│   │       ├── Register.vue    # 注册页
│   │       └── Layout.vue      # 布局框架
│   ├── Dockerfile
│   ├── nginx.conf
│   └── vite.config.js
├── docker-compose.yml
├── 模型.pkl                    # XGBoost 模型文件
├── test3.xlsx                  # 测试数据
└── README.md
```

---

## 快速开始

### 环境要求

- Python 3.8+
- Node.js 16+
- npm

### 1. 克隆项目

```bash
git clone <repository-url>
cd 模型预测
```

### 2. 启动后端

```bash
cd backend

# 创建虚拟环境（推荐）
python -m venv venv

# Windows 激活
venv\Scripts\activate
# Linux/Mac
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt

# 启动
python run.py
```

后端运行在 `http://localhost:5000`，首次启动自动创建数据库。

### 3. 启动前端

```bash
cd frontend
npm install
npm run dev
```

前端运行在 `http://localhost:3000`，Vite 自动代理 `/api` 到后端。

### 4. 访问系统

浏览器打开 `http://localhost:3000`

**默认管理员账号：**
- 用户名：`admin`
- 密码：`admin123`

---

## Docker 部署

### Docker Compose（推荐）

```bash
docker-compose up -d
```

### 单独构建

```bash
# 后端
docker build -f backend/Dockerfile -t ins-fraud-backend .
docker run -d -p 5000:5000 --name backend ins-fraud-backend

# 前端
docker build -f frontend/Dockerfile -t ins-fraud-frontend .
docker run -d -p 3000:80 --name frontend ins-fraud-frontend
```

---

## 系统功能

### 三级角色权限

| 角色 | 权限范围 |
|------|----------|
| 理赔审核员 | 案件录入、查看、人工复核 |
| 风控管理员 | 案件管理、数据大屏、预测、可视化、报表导出 |
| 系统管理员 | 以上全部 + 用户管理、系统配置、模型管理 |

### 页面功能

| 页面 | 功能描述 |
|------|----------|
| 风控数据大屏 | 案件总数、欺诈率、审核通过率、实时趋势图表 |
| 案件管理 | 多条件搜索、动态列表、单条录入、Excel 批量导入、批量操作（预测/通过/拒赔/归档/删除）、模板下载、数据导出 |
| 智能风控预测 | 单条案件预测、批量预测、预测结果展示、AI 报告生成 |
| 人工审核审批 | 左右分栏工作台，左侧待复核列表、右侧案件详情 + AI 分析报告 + 复核操作 |
| 数据可视化 | 年龄段风险分布、医院案件量对比、状态统计、趋势图 + AI 数据问答 |
| 用户管理 | 用户 CRUD、角色分配、状态启用/禁用 |
| 系统配置 | 模型版本管理（上传/切换）、风险阈值滑块、操作日志实时监控 |

---

## API 接口

### 用户认证
| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/user/login` | 登录 |
| POST | `/api/user/register` | 注册 |
| GET | `/api/user/info` | 获取当前用户信息 |
| GET | `/api/user/list` | 用户列表 |
| PUT | `/api/user/update` | 更新用户 |
| DELETE | `/api/user/delete` | 删除用户 |

### 案件管理
| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/case/list` | 案件分页列表 |
| POST | `/api/case/add` | 单条录入 |
| POST | `/api/case/import` | Excel 批量导入 |
| GET | `/api/case/detail/<id>` | 案件详情 |
| DELETE | `/api/case/delete/<id>` | 删除案件 |
| POST | `/api/case/batch-delete` | 批量删除 |
| POST | `/api/case/batch-update-status` | 批量更新状态 |
| GET | `/api/case/export` | 导出 Excel |
| GET | `/api/case/sources` | 数据来源列表 |

### 风控预测
| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/predict/single` | 单条预测 |
| GET | `/api/predict/batch` | 批量预测 (SSE 流式) |
| GET | `/api/predict/feature-importance` | 特征重要性 |
| GET | `/api/predict/model-info` | 模型信息 |

### 审核审批
| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/review/add` | 加入复核队列 |
| GET | `/api/review/pending` | 待复核列表 |
| POST | `/api/review/submit` | 提交复核结果 |
| POST | `/api/review/upload` | 上传佐证材料 |
| GET | `/api/review/history` | 复核历史 |

### AI 功能
| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/ai/report` | 生成 AI 分析报告 |
| POST | `/api/ai/review-suggestion` | AI 复核建议 |
| POST | `/api/ai/data-analysis` | AI 数据解读 |

### 系统管理
| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/system/config` | 获取系统配置 |
| PUT | `/api/system/config` | 更新系统配置 |
| GET | `/api/system/models` | 模型版本列表 |
| POST | `/api/system/model/upload` | 上传模型 |
| PUT | `/api/system/model/switch/<id>` | 切换模型版本 |
| GET | `/api/system/logs` | 操作日志 |
| GET | `/api/system/logs/export` | 导出日志 |

### 统计
| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/stats/overview` | 风控概览数据 |
| GET | `/api/stats/trend` | 趋势数据 |
| GET | `/api/stats/age-distribution` | 年龄段分布 |
| GET | `/api/stats/hospital-ranking` | 医院排名 |
| GET | `/api/stats/status-distribution` | 状态分布 |

---

## AI 模型配置

编辑 `backend/app/utils/ai_client.py`：

```python
API_KEY = "your-dashscope-api-key"
API_URL = "https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions"
MODEL_NAME = "qwen3.5-flash"
```

---

## 常见问题

### 后端启动报错
```bash
pip install -r requirements.txt --force-reinstall
```

### 前端白屏
```bash
rm -rf node_modules && npm install
```

### 数据库问题
删除 `backend/instance/data.db` 后重启后端即可自动重建。

### AI 功能不可用
确认 `ai_client.py` 中 API Key 有效且配额充足。

---

## License

MIT
