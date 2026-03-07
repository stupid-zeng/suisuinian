# 碎碎念项目架构规划

## 📋 一、Streamlit 云端部署文件（第一版）

### 核心文件清单

```
碎碎念/
├── app.py                          # ✅ Streamlit 主入口
├── requirements-streamlit.txt          # ✅ Streamlit 依赖
├── requirements.txt                  # ✅ 后端 API 依赖（备用）
├── CHANGELOG.md                    # ✅ 更新日志
│
├── src/
│   ├── models/
│   │   └── inspiration.py          # ✅ 灵感数据模型
│   │
│   ├── services/
│   │   ├── ai_service.py            # ✅ AI 服务（含新功能）
│   │   ├── inspiration_service.py    # ✅ 灵感 CRUD 操作
│   │   └── analysis_service.py     # ✅ 分析服务（可选）
│   │
│   └── utils/
│       ├── config_loader.py          # ✅ 配置加载
│       └── file_handler.py         # ✅ 文件处理
│
├── data/
│   └── inspirations.json            # ✅ 数据存储（云端使用数据库）
│
└── config/
    └── config.json                # ✅ 配置文件
```

### 上传到 GitHub（Streamlit Cloud 部署）
```bash
git add app.py requirements-streamlit.txt CHANGELOG.md
git add src/models/inspiration.py
git add src/services/ai_service.py
git add src/services/inspiration_service.py
git add src/services/analysis_service.py
git add src/utils/config_loader.py
git add src/utils/file_handler.py
git add data/
git add config/
git commit -m "部署到 Streamlit Cloud"
git push origin main
```

### 保留但不上传（本地开发）
- `.agents/`, `.claude/`, `.continue/` - IDE 配置
- `.vscode/` - VSCode 配置
- `Dockerfile`, `docker-compose.yml` - 本地 Docker 部署
- `nginx.conf`, `deploy.sh` - 本地部署脚本
- `templates/` - 如果未使用

### 可删除（不使用）
- `src/ui/console_ui.py` - 命令行界面
- `src/web_app.py` - Flask 版本（已用 Streamlit）
- `src/main.py` - 命令行入口
- `src/models/category.py` - 如果未使用
- `src/models/prompt_template.py` - 如果未使用
- `src/services/category_service.py` - 如果未使用
- `src/services/prompt_service.py` - 如果未使用
- `src/services/monthly_report_service.py` - 已合并到 ai_service
- `src/schedulers.py` - 独立调度器（云端不适合）
- `src/utils/text_processor.py` - 如果未使用

---

## 🏗 二、原生 APP 架构规划（第二版）

### 整体架构

```
┌─────────────────────────────────────────────────────────────┐
│                   移动端用户                            │
│           (React Native / Flutter App)               │
└────────────────────────┬────────────────────────────────────┘
                     │ HTTPS API
                     ▼
┌─────────────────────────────────────────────────────────────┐
│              云端服务器 (阿里云/腾讯云)                 │
│                                                      │
│  ┌──────────────────────────────────────────────┐         │
│  │         FastAPI 后端服务                  │         │
│  │                                              │         │
│  │  ┌─────────────────────────────────┐     │         │
│  │  │  API 接口层                │     │         │
│  │  │  - /api/inspiration          │     │         │
│  │  │  - /api/ai/summarize       │     │         │
│  │  │  - /api/ai/summary         │     │         │
│  │  │  - /api/ai/suggestion       │     │         │
│  │  └─────────────────────────────────┘     │         │
│  │                                              │         │
│  │  ┌─────────────────────────────────┐     │         │
│  │  │  业务逻辑层                 │     │         │
│  │  │  - AIService                  │     │         │
│  │  │  - InspirationService         │     │         │
│  │  └─────────────────────────────────┘     │         │
│  │                                              │         │
│  └──────────────────────────────────────────┘         │
│         │                                              │
│         ▼                                              │
│  ┌──────────────────────────────────────────────┐         │
│  │  数据层                            │         │
│  │  - PostgreSQL / MongoDB                       │         │
│  │  - SQLAlchemy ORM                             │         │
│  └──────────────────────────────────────────────┘         │
│         │                                              │
│         ▼                                              │
│  ┌──────────────────────────────────────────────┐         │
│  │  外部服务                          │         │
│  │  - GLM-4 API (智谱AI)                      │         │
│  │  - 推送服务 (FCM/APNs)                     │         │
│  │  - OSS 对象存储 (文件上传)                     │         │
│  └──────────────────────────────────────────────┘         │
└─────────────────────────────────────────────────────────────┘
```

---

### 技术选型对比

#### 前端框架

| 框架 | 优势 | 劣势 | 推荐度 |
|-------|------|--------|--------|
| **Flutter** | 单一代码库、热重载、性能好 | Dart 语言学习成本 | ⭐⭐⭐⭐⭐ (强烈推荐) |
| React Native | 生态丰富、组件多 | 性能一般、打包大 | ⭐⭐⭐⭐ |
| Uni-app | Vue 语法、上手快 | 性能一般、生态小 | ⭐⭐⭐ |
| 原生开发 | 性能最优 | 需要两套代码 | ⭐⭐ |

**推荐：Flutter** - 跨平台一套代码，性能好，适合离线功能

#### 后端框架

| 框架 | 优势 | 劣势 | 推荐度 |
|-------|------|--------|--------|
| **FastAPI** | 性能高、自动文档、异步 | 相对较新 | ⭐⭐⭐⭐⭐ (推荐) |
| Flask | 简单、成熟 | 同步、扩展性一般 | ⭐⭐⭐ |
| Django | 功能全、ORM 集成 | 较重、学习成本高 | ⭐⭐⭐⭐ |

**推荐：FastAPI** - 与 Streamlit 共享 Python 代码，性能高

#### 数据库

| 数据库 | 优势 | 劣势 | 推荐度 |
|-------|------|--------|--------|
| **PostgreSQL** | 关系型、可靠、功能全 | 需要独立部署 | ⭐⭐⭐⭐⭐ |
| MongoDB | 灵活、易扩展 | 事务支持弱 | ⭐⭐⭐⭐ |
| SQLite | 简单、无需部署 | 并发差、不适合云 | ⭐⭐ |

**推荐：PostgreSQL** - 阿里云/腾讯云 RDS 都支持

#### 云服务商

| 服务商 | 产品 | 价格 | 推荐度 |
|-------|------|--------|--------|
| **阿里云** | ECS + RDS + OSS | 按需付费 | ⭐⭐⭐⭐⭐ |
| 腾讯云 | CVM + TencentDB | 按需付费 | ⭐⭐⭐⭐ |
| Vercel | Serverless | 免费额度 | ⭐⭐⭐ (不适合后端) |

**推荐：阿里云** - 稳定、文档好、与 GitHub 集成方便

---

### 原生 APP 核心功能

#### 1. 离线功能
```
App 本地存储（SQLite）
├── 语音录音 + 本地转写（Web Speech API）
├── 灵感 CRUD（本地 SQLite）
├── AI 总结（联网时调用）
└── 数据同步（联网时自动上传）
```

#### 2. 推送通知
```
FCM (Android) / APNs (iOS)
├── 定时汇总完成推送
├── 每周/每月汇总提醒
└── 新灵感同步确认
```

#### 3. 本地存储
```
SQLite 本地数据库
├── inspirations 表（灵感）
├── summaries 表（AI总结）
└── reports 表（汇总报告）
```

#### 4. 云端同步
```
API 调用逻辑
├── 自动同步（联网时）
├── 手动同步（下拉刷新）
└── 冲突解决（时间戳）
```

---

## 📁 后端 API 接口设计

### FastAPI 项目结构

```
backend/
├── main.py                         # FastAPI 入口
├── api/
│   ├── routes/
│   │   ├── inspiration.py       # 灵感相关 API
│   │   ├── ai.py              # AI 相关 API
│   │   └── report.py          # 汇总报告 API
│   ├── models/                 # SQLAlchemy ORM 模型
│   ├── schemas/                # Pydantic 数据验证
│   └── middleware/            # 中间件（认证等）
├── core/
│   ├── config.py               # 配置管理
│   ├── database.py             # 数据库连接
│   └── security.py            # 安全相关
├── services/                 # 业务逻辑（复用现有）
│   ├── ai_service.py
│   ├── inspiration_service.py
│   └── report_service.py
└── utils/                   # 工具函数
```

### API 端点

```
# 灵感管理
POST   /api/inspirations              # 创建灵感
GET    /api/inspirations              # 获取所有灵感
GET    /api/inspirations/{id}         # 获取单个灵感
PUT    /api/inspirations/{id}         # 更新灵感
DELETE /api/inspirations/{id}         # 删除灵感
GET    /api/inspirations?start=xxx&end=xxx  # 按日期范围查询

# AI 服务
POST   /api/ai/summarize           # 语音转写总结
POST   /api/ai/summary             # 定期汇总
POST   /api/ai/suggestion           # 个性化建议
POST   /api/ai/generate            # 生成灵感

# 用户认证
POST   /api/auth/login               # 登录
POST   /api/auth/register            # 注册
POST   /api/auth/refresh            # 刷新 Token

# 同步
POST   /api/sync/upload             # 上传本地数据
GET    /api/sync/download           # 下载云端数据
POST   /api/sync/merge             # 合并冲突数据
```

---

## 🚀 开发路线图

### Phase 1: Streamlit 云端部署（已完成 ✅）
- [x] 实现三个场景的 AI 功能
- [x] 5类分类系统
- [x] Streamlit 界面更新
- [x] 清理不必要的文件

### Phase 2: 后端 API 开发
- [ ] 创建 FastAPI 项目结构
- [ ] 设计数据库模型（PostgreSQL）
- [ ] 实现 API 端点
- [ ] 集成现有 services
- [ ] 添加用户认证（JWT）
- [ ] 部署到阿里云 ECS

### Phase 3: 原生 APP 开发
- [ ] Flutter 项目初始化
- [ ] 本地 SQLite 集成
- [ ] UI/UX 设计
- [ ] 语音录制功能
- [ ] AI 总结功能
- [ ] 云端同步逻辑
- [ ] 推送通知集成
- [ ] 离线功能优化

### Phase 4: 优化与上线
- [ ] 性能优化
- [ ] 安全加固
- [ ] 错误处理完善
- [ ] 应用商店发布
- [ ] 文档完善

---

## 💾 数据迁移计划

### 从 JSON 到 PostgreSQL

```sql
-- 创建表
CREATE TABLE inspirations (
    id UUID PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    description TEXT NOT NULL,
    category VARCHAR(50) NOT NULL,
    suggestions TEXT[],
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW(),
    user_id UUID NOT NULL  -- 多用户支持
);

CREATE TABLE users (
    id UUID PRIMARY KEY,
    username VARCHAR(100) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT NOW()
);
```

### 数据迁移脚本

```python
# 从本地 JSON 导入到 PostgreSQL
from services.inspiration_service import InspirationService
from core.database import SessionLocal

inspiration_service = InspirationService()
inspirations = inspiration_service.get_all_inspirations()

db = SessionLocal()
for insp in inspirations:
    db_insp = Inspiration(**insp)
    db.add(db_insp)

db.commit()
```

---

## 📞 后续问题

在开始 Phase 2 之前，请确认：
1. **后端技术栈**：FastAPI + PostgreSQL？
2. **云服务商**：阿里云还是腾讯云？
3. **前端框架**：Flutter 还是 React Native？
4. **是否需要用户系统**：多用户还是单用户？
5. **是否需要推送**：FCM 还是其他推送服务？

---

*文档更新时间：2026-03-07*
