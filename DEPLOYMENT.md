# 部署与打包指南

> 面向开发者与部署人员，涵盖开发环境启动、生产构建与桌面安装包生成。

---

## 一、开发环境启动

### 1. 克隆/准备项目

确保项目已完整下载到本地，例如：

```powershell
cd C:\Users\huang\Desktop\bd
```

### 2. 准备 API Key

在项目根目录创建 `api_key.txt`，写入 Moonshot API Key：

```text
sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

### 3. 启动后端

```powershell
cd backend
.\venv\Scripts\python.exe -m uvicorn main:app --reload --port 8000
```

后端将运行在 `http://127.0.0.1:8000`，并自动初始化 DuckDB 数据库。

### 4. 启动前端（浏览器版）

```powershell
cd frontend
npm install   # 首次执行
npm run dev
```

前端将运行在 `http://localhost:5173`，并通过 Vite 代理自动转发 `/api` 到后端。

### 5. 启动 Tauri 桌面开发版

```powershell
cd frontend
$env:PATH += ";$env:USERPROFILE\.cargo\bin"
npm run tauri:dev
```

> 注意：Tauri dev 模式不会自动启动后端，需保持终端 1 的后端进程运行。

---

## 二、生产构建

### 构建前端静态资源

```powershell
cd frontend
npm run build
```

产物输出到 `frontend/dist/`。

### 构建后端独立可执行文件

```powershell
cd backend
.\venv\Scripts\python.exe build.py
```

产物输出到 `backend/dist/backend_server.exe`。该 exe 包含：

* FastAPI 服务与全部路由
* 嵌入的 prompt 模板
* 打包时一同带入的 `DataEngineer.csv` 和 `api_key.txt`

> 运行时，Tauri 桌面壳会将只读资源复制到用户的 `AppData` 可写目录，确保数据库正常创建。

---

## 三、Tauri 桌面安装包构建

### 前置条件

* 已安装 Rust 工具链（`cargo --version` 正常）
* 已生成 `backend/dist/backend_server.exe`
* Windows 系统（已自动处理 MSVC 依赖）

### 构建命令

```powershell
cd frontend
$env:PATH += ";$env:USERPROFILE\.cargo\bin"
npm run tauri:build
```

### 构建流程说明

1. `npm run build` — 编译 Vue 前端为静态文件
2. `cargo build --release` — 编译 Tauri Rust 主程序
3. 自动下载 NSIS 打包工具
4. 生成 Windows 安装程序

### 最终产物

```
frontend/src-tauri/target/release/bundle/nsis/JobAnalysis_0.1.0_x64-setup.exe
```

文件大小约 59 MB，包含完整的前端资源、后端 exe 与安装脚本。

---

## 四、桌面端运行说明

### 首次启动

1. 双击安装包完成安装
2. 打开桌面应用
3. Tauri 主进程自动启动 `backend_server.exe`
4. 后端初始化数据库（约 1~3 秒）
5. 前端检测到后端就绪后，即可正常使用

### 数据目录

桌面版的数据文件（数据库、日志）存储在：

```
%APPDATA%\com.jobanalysis.app\
```

### 退出与清理

关闭窗口时，Tauri 主进程会自动 `kill` 后端子进程，无需手动干预。

---

## 五、常见问题（部署侧）

### Q1：Tauri build 报错找不到 cargo？

确保 Rust 已安装且 PATH 包含 `%USERPROFILE%\.cargo\bin`：

```powershell
$env:PATH += ";$env:USERPROFILE\.cargo\bin"
```

### Q2：PyInstaller 打包后 exe 无法启动？

* 检查 `backend/venv` 中是否已安装所有依赖
* 检查 `server_entry.py` 是否存在
* 检查 `build.py` 中的 `--add-data` 路径是否正确

### Q3：安装后 AI 功能不可用？

* 确认安装包内是否包含 `api_key.txt`
* 确认 `api_key.txt` 中写入的是真实有效的 Key
* 首次启动后检查 `%APPDATA%\com.jobanalysis.app\api_key.txt` 是否存在

### Q4：如何更新桌面版？

重新执行 `npm run tauri:build`，生成新的安装包后覆盖安装即可。

---

## 六、依赖清单

### Python 后端依赖

```text
fastapi==0.111.0
uvicorn[standard]==0.29.0
pandas==2.2.2
duckdb==0.10.2
python-multipart==0.0.9
pydantic==2.7.1
pydantic-settings==2.2.1
pyinstaller==6.19.0
openai
```

### Node 前端依赖

主要依赖：

```text
vue@^3.5.31
vue-router@^5.0.4
pinia@^3.0.4
element-plus@^2.13.7
echarts@^6.0.0
axios@^1.15.0
vite@^8.0.3
@tauri-apps/cli@^2.10.1
```

---

祝您部署顺利！
