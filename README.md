# 招聘岗位与就业分析可视化系统

> 基于数据工程师专题的岗位招聘数据集，提供多维可视化分析、AI 智能解读、结构化导出与 Windows 桌面端一体化体验。

---

## 项目简介

本项目是一个面向课程展示、答辩与轻量报告交付的**数据可视化 + AI 分析**综合系统。核心功能包括：

* **数据导入与清洗**：将 CSV 招聘数据自动清洗并写入本地 DuckDB 数据库
* **Dashboard 总览**：KPI 卡片 + 岗位级别分布/热门城市/热门技能可视化
* **城市分析**：按州筛选，查看城市岗位数量与平均薪资 TOP 排行，支持明细表
* **薪资分析**：箱线图展示五数概括、公司规模对比、行业对比、整体薪资统计与明细表
* **技能分析**：热门技能排行、技能薪资对比、技能-岗位级别热力图与技能明细表
* **AI 智能助手**：基于当前页面数据的一键结构化 AI 解读，以及支持多轮对话的 AI 问答助手
* **页面整合导出**：支持将当前分析页导出为 Markdown 摘要或 PDF 简报（含图表、表格、AI 解读）
* **Windows 桌面端**：基于 Tauri v2 打包的独立桌面应用，开箱即用

---

## 技术栈

| 层级 | 技术 |
|------|------|
| 后端 | Python 3.11, FastAPI, Uvicorn, DuckDB, Pandas, PyInstaller 6.19.0 |
| 前端 | Vue 3, TypeScript, Vite 8, Element Plus, ECharts, Pinia |
| 桌面壳 | Tauri v2 (Rust 1.94.1), NSIS 安装包 |
| AI 服务 | Moonshot Kimi API (OpenAI-compatible) |
| 导出库 | jspdf, html2canvas |

---

## 项目结构

```
C:\Users\huang\Desktop\bd
├── backend/                 # FastAPI 后端
│   ├── main.py              # 服务入口
│   ├── config.py            # 配置与路径解析
│   ├── build.py             # PyInstaller 打包脚本
│   ├── server_entry.py      # 桌面端专用启动入口
│   ├── routers/             # API 路由
│   ├── services/            # 业务逻辑（含 AI 服务）
│   ├── models/              # Pydantic 模型
│   ├── prompts/             # AI prompt 模板
│   └── db/                  # 数据库连接
├── frontend/                # Vue 前端
│   ├── src/
│   │   ├── views/           # 页面组件（Dashboard/City/Salary/Skills/AI/About）
│   │   ├── components/      # 图表组件、AI 弹窗
│   │   ├── api/             # 请求封装
│   │   ├── stores/          # Pinia 状态
│   │   ├── utils/           # 导出工具函数
│   │   └── layout/          # 布局组件
│   └── src-tauri/           # Tauri 配置与 Rust 源码
├── data/                    # DuckDB 数据库文件
├── DataEngineer.csv         # 默认数据集（2,500+ 条）
├── api_key.txt              # Kimi API Key（需自行准备）
└── *.md                     # 项目文档
```

---

## 快速开始

### 环境要求

* Node.js >= 20
* Python 3.11
* Rust + Cargo（仅打包桌面端时需要）

### 1. 准备 API Key

在项目根目录创建 `api_key.txt`，写入有效的 Moonshot API Key：

```text
sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

### 2. 启动开发版

**终端 1 - 后端：**

```powershell
cd backend
.\venv\Scripts\python.exe -m uvicorn main:app --reload --port 8000
```

**终端 2 - 前端：**

```powershell
cd frontend
npm install
npm run dev
```

浏览器访问 `http://localhost:5173`。

### 3. 运行桌面开发版

```powershell
cd frontend
$env:PATH += ";$env:USERPROFILE\.cargo\bin"
npm run tauri:dev
```

> 开发模式下后端仍需手动保持运行。

---

## 核心功能说明

### 1. 可视化分析页

| 页面 | 图表 | 明细表 | 导出能力 |
|------|------|--------|----------|
| **Dashboard** | 岗位级别环形图、热门城市/技能柱状图 | 热门城市 TOP 10、热门技能 TOP 10 | PNG 单图 / Markdown / PDF |
| **City Analysis** | 城市岗位数量 TOP 15、城市平均薪资 TOP 15 | 城市岗位与薪资明细 | PNG 单图 / Markdown / PDF |
| **Salary Analysis** | 岗位级别箱线图、公司规模/行业对比柱状图 | 岗位级别薪资五数明细 | PNG 单图 / Markdown / PDF |
| **Skills Analysis** | 热门技能 TOP 15、技能薪资对比、技能-岗位级别热力图 | 技能热度与薪资明细 | PNG 单图 / Markdown / PDF |

### 2. AI 智能解读

* **结构化输出**：统一采用"结论 → 数据依据 → 建议关注点"三段式结构，避免模型自由发挥
* **数据来源透明**：每条 AI 回答均标注数据上下文（如"薪资分析数据""城市分析数据 (state=CA)"）
* **双入口设计**：
  * 分析页标题栏的"AI 解读当前页面"——生成当前视图综合分析
  * AI Assistant 页面——支持围绕薪资/城市/技能/Dashboard 的自由问答
* **友好错误提示**：后端统一封装 `_friendly_error_message()`，将 401/429/超时/断网等异常转换为用户可理解的中文提示

### 3. 导出功能

* **单图导出**：各分析页支持将 ECharts 图表一键导出为 PNG
* **AI 文本导出**：AI 解读弹窗支持"复制内容"和"导出 .txt"；AI Assistant 支持"复制对话"和"导出 Markdown"
* **页面整合导出**：各分析页与 AI Assistant 页均支持导出：
  * **Markdown**：包含标题、筛选条件、KPI、图表 Base64 图片、明细表格、AI 解读
  * **PDF**：由 `html2canvas` + `jspdf` 生成，排版清晰，适合作为报告附录

### 4. Windows 桌面端

* 基于 **Tauri v2** 构建，安装包体积适中
* 启动时自动拉起内置后端 `backend_server.exe`
* 首次启动自动将 `DataEngineer.csv` 和 `api_key.txt` 复制到用户数据目录
* 退出时自动结束后端进程

---

## 打包与发布

### 打包后端独立 exe

```powershell
cd backend
.\venv\Scripts\python.exe build.py
```

产物：`backend/dist/backend_server.exe`

### 打包 Windows 桌面安装包

```powershell
cd frontend
$env:PATH += ";$env:USERPROFILE\.cargo\bin"
npm run tauri:build
```

产物：

```
frontend/src-tauri/target/release/bundle/nsis/JobAnalysis_0.1.0_x64-setup.exe
```

双击安装后即可获得完整的 Windows 桌面应用，无需额外配置 Python 环境。

---

## 主要开发历程

1. **阶段 1：核心分析页搭建** — Dashboard、City、Salary、Skills、Import 页及对应后端接口
2. **阶段 2：AI 结构化优化** — 统一 Prompt 模板、三段式输出约束、数据来源标注、友好错误提示映射
3. **阶段 3：明细表补全** — 在 City/Salary/Skills 页下方补充与图表对应的明细数据表格
4. **阶段 4：产品化收尾** — 图表 PNG 导出、AI 文本导出、页面整合导出（Markdown/PDF）、About 页、Tauri 桌面打包

---

## 注意事项

* 首次使用桌面版时，系统会自动将 `DataEngineer.csv` 和 `api_key.txt` 复制到用户数据目录，确保数据库和 AI 功能正常工作。
* 桌面版启动时会自动拉起内置后端服务，退出时自动清理。
* 若 `api_key.txt` 缺失或无效，AI 功能将返回友好的错误提示，不会影响其他分析页面。
* 各分析页在导出 Markdown/PDF 时，优先使用当前页面已有的响应式状态，**无需额外请求后端接口**。

---

## 文档索引

* [USER_GUIDE.md](./USER_GUIDE.md) — 用户操作手册
* [DEPLOYMENT.md](./DEPLOYMENT.md) — 部署与打包指南
* [DEMO_SCRIPT.md](./DEMO_SCRIPT.md) — 课堂演示脚本
* [PROJECT_HIGHLIGHTS.md](./PROJECT_HIGHLIGHTS.md) — 项目亮点与答辩要点
