# 招聘岗位与就业分析可视化系统 —— 项目总体规划文档

> 版本：v1.0  
> 阶段：规划分析模式（Plan Mode）  
> 目标：基于本地真实数据集完成系统性规划、技术分析、架构设计与分阶段实施路线设计

---

## 一、本地四个数据集分析结果

### 1.1 数据集总览

| 数据集文件 | 记录数 | 字段数 | 数据性质 | 整体质量评级 |
|-----------|-------|-------|---------|------------|
| `DataEngineer.csv` | 2,528 | 15 | 真实招聘数据（Glassdoor） | 四星 |
| `job_market.csv` | 250 | 13 | 结构化模拟/采样数据 | 三星 |
| `naukri_com-job_sample.csv` | 22,000 | 14 | 真实印度招聘数据（Naukri） | 两星 |
| `job_salary_prediction_dataset.csv` | 250,000 | 10 | 合成/模拟数据 | 两星 |

### 1.2 逐个数据集详细分析

#### A. DataEngineer.csv — Glassdoor 数据工程师岗位数据

**基础信息：**
- 记录数：2,528 条
- 字段数：15 个
- 缺失值：无缺失值（所有字段完整）
- 数据时效：近似 2019-2021 年美国招聘市场数据

**字段列表与质量评估：**

| 字段名 | 类型 | 含义 | 质量 | 分析价值 |
|-------|------|------|------|---------|
| `Job Title` | 文本 | 岗位名称 | 优 | 高，可做多级分类 |
| `Salary Estimate` | 文本 | 薪资估算区间 | 良 | 高，100%可被正则提取为 min/max |
| `Job Description` | 长文本 | 岗位描述 | 优 | 高，可提取技能关键词 |
| `Rating` | 数值 | 公司评分 | 中（234条为-1） | 中，可做公司质量筛选 |
| `Company Name` | 文本 | 公司名称 | 优 | 中 |
| `Location` | 文本 | 城市, 州 | 优 | 高，标准美国城市格式 |
| `Headquarters` | 文本 | 总部地址 | 良 | 低 |
| `Size` | 文本 | 公司规模 | 良（63条Unknown，119条-1） | 中 |
| `Founded` | 整数 | 成立年份 | 良（部分-1） | 中 |
| `Type of ownership` | 文本 | 所有制类型 | 优 | 中 |
| `Industry` | 文本 | 行业 | 优 | 高 |
| `Sector` | 文本 |  sector | 优 | 高 |
| `Revenue` | 文本 | 公司营收 | 良 | 中 |
| `Competitors` | 文本 | 竞争对手 | 良（大量-1） | 低，建议暂弃 |
| `Easy Apply` | 文本 | 是否快速申请 | 良 | 低 |

**关键发现：**
- 薪资字段解析难度低：经正则测试，`$80K-$150K (Glassdoor est.)` 与 `$82K-$130K(Employer est.)` 两种格式均可 100% 提取为数值区间（min=80, max=150，单位：千美元/年）。
- 岗位主题集中：以 Data Engineer 为核心，兼有 Senior Data Engineer、Software Engineer、Big Data Engineer、Machine Learning Engineer 等，天然适合做数据工程师岗位专题分析。
- 城市字段规范：统一为 `City, State` 格式（如 `Houston, TX`），便于做地理分布分析。
- 公司信息丰富：Rating、Size、Industry、Sector、Revenue 可支撑公司特征与薪资的交叉分析。

#### B. job_market.csv — 小型结构化岗位数据集

**基础信息：**
- 记录数：250 条
- 字段数：13 个
- 缺失值：`job_type` 11.6%、`category` 8.0%、`experience_required` 17.2%、`skills` 20.0%

**字段质量评估：**

| 字段名 | 质量 | 说明 |
|-------|------|------|
| `job_title` | 优 | 标准岗位名 |
| `company` | 优 | 公司名 |
| `location` | 优 | 美加城市 |
| `salary_min` / `salary_max` | 优 | 已经是清洗后的整数，无需额外解析 |
| `experience_required` | 良 | 数值型，但 17.2% 缺失 |
| `education_level` | 优 | 规范（Bachelor's, Master's, PhD, Associate, High School, Unspecified）|
| `skills` | 良 | 逗号分隔的具体技术栈（如 `AWS, Python, Kubernetes, Git`），但 20% 缺失 |
| `publication_date` | 优 | 日期字段 |

**关键发现：**
- 这是四个数据集中结构化程度最高的文件，字段设计几乎完全符合本项目的分析需求。
- 致命短板：样本量过小。250 条记录无法支撑丰富的城市分布、技能排行、公司规模交叉分析，图表会显得单薄。
- 适合作为多数据集融合演示或字段映射模板，但不适合单独作为主数据集。

#### C. naukri_com-job_sample.csv — 印度 Naukri 招聘样本

**基础信息：**
- 记录数：22,000 条
- 字段数：14 个
- 缺失值：`education` 9.1%、`joblocation_address` 2.3%、`numberofpositions` 79.7%、`payrate` 0.4%、`postdate` 0.1%、`site_name` 81.9%、`skills` 2.4%

**字段质量评估：**

| 字段名 | 质量 | 说明 |
|-------|------|------|
| `company` | 良 | 8469 个唯一值，较分散 |
| `education` | 极差 | 2355 种不同值，自由文本且格式极度混乱 |
| `experience` | 良 | 147 种不同值，格式为 `X - Y yrs`，可提取 |
| `industry` | 良 | 63 个行业类别 |
| `jobdescription` | 良 | 长文本 |
| `joblocation_address` | 差 | 2329 种不同值，城市名称混乱 |
| `jobtitle` | 差 | 17564 种不同值，极度分散 |
| `payrate` | 极差 | 15849 条（72%）为 `Not Disclosed by Recruiter`；其余为印度卢比格式，含大量政府薪酬带描述 |
| `postdate` | 良 | 2015-2016 年数据，时效性差 |
| `skills` | 中 | 仅 45 个类别，但均为大类，不是具体技术栈 |
| `site_name` | 极差 | 81.9% 缺失 |

**关键发现：**
- 虽然记录数最多，但字段清洗成本极高，远超课程项目合理时间范围。
- 72% 薪资缺失意味着无法做有意义的薪资分析。
- 教育是自由文本，城市名称混乱，技能粒度太粗。
- 明确建议：第一版放弃此数据集。

#### D. job_salary_prediction_dataset.csv — 薪资预测合成数据集

**基础信息：**
- 记录数：250,000 条
- 字段数：10 个
- 缺失值：无

**字段质量评估：**

| 字段名 | 质量 | 说明 |
|-------|------|------|
| `job_title` | 良 | 10 个常见岗位，分布均匀 |
| `experience_years` | 优 | 整数 |
| `education_level` | 优 | 5 个级别 |
| `skills_count` | 中 | 仅为技能数量（1-19），没有具体技能名称 |
| `industry` | 良 | 10 个行业 |
| `company_size` | 良 | Small / Medium / Large |
| `location` | 中 | 国家级别，粒度太粗 |
| `remote_work` | 优 | Hybrid / Yes / No |
| `certifications` | 中 | 整数（0-5），含义模糊 |
| `salary` | 优 | 单一整数薪资 |

**关键发现：**
- 数据过于完美，均匀分布，明显是合成/模拟生成，缺乏真实招聘数据的噪声与业务特征。
- 缺少具体技能列表、公司名称、岗位描述、发布时间等关键字段，导致无法做技能词云、公司分析、JD 解读等亮点功能。
- 课程展示时使用合成数据会大幅降低项目的真实感和说服力。
- 明确建议：放弃此数据集。

### 1.3 四个数据集适用性比较与主数据集选择

| 维度 | DataEngineer.csv | job_market.csv | naukri_com-job_sample.csv | job_salary_prediction_dataset.csv |
|------|------------------|----------------|---------------------------|-----------------------------------|
| 样本量 | 中等（2,528） | 过少（250） | 大（22,000） | 极大（250,000） |
| 数据真实性 | 真实招聘数据 | 可能为模拟 | 真实但过时 | 明显合成 |
| 薪资可分析性 | 优（100%可解析） | 优（已数值化） | 极差（72%缺失） | 优 |
| 城市规范性 | 优 | 优 | 极差 | 过粗（国家） |
| 技能可提取性 | 优（可从JD提取） | 良（逗号分隔） | 差（仅大类） | 无具体技能 |
| 学历规范性 | 需提取/缺失 | 优 | 极差 | 优 |
| 清洗工作量 | 中等 | 低 | 极高 | 低 |
| 课程展示效果 | 高（真实感强） | 中（量太少） | 低（印度数据+混乱） | 低（合成数据无说服力） |
| 推荐角色 | 主数据集 | 补充/融合演示 | 不建议使用 | 不建议使用 |

### 1.4 主数据集推荐结论（明确）

**推荐主数据集：DataEngineer.csv**

**推荐理由：**
1. 真实性强：来源为 Glassdoor 真实招聘岗位，课程汇报时具有说服力。
2. 字段丰富：15 个字段覆盖岗位名称、薪资、公司信息、地理位置、行业 sector、岗位描述，足以支撑多维分析与可视化。
3. 主题聚焦：岗位围绕 Data Engineer 生态展开，可明确定位为数据工程师岗位分析专题系统，避免做成大而全但浅薄的通用平台。
4. 清洗可控：无缺失值，薪资字段 100% 可正则解析，城市格式统一，清洗工作量在课程项目时间范围内完全可控。
5. JD 价值高：`Job Description` 长文本可通过关键词匹配提取技能（SQL、Python、Spark、AWS 等），支撑技能分析页面。

**不推荐其他数据集作为主数据集的原因：**
- `job_market.csv`：样本量仅 250 条，无法生成有说服力的图表。
- `naukri_com-job_sample.csv`：字段极度混乱，72% 薪资缺失，清洗成本过高，2015-2016 年的印度数据与美国市场主题不符。
- `job_salary_prediction_dataset.csv`：合成数据缺乏真实业务细节，没有具体技能、公司名和 JD，展示效果差。

**关于其他数据集的使用建议：**
- 第一版（MVP）仅使用 `DataEngineer.csv` 一个主数据集，确保核心功能完整、图表丰富、主题聚焦。
- `job_market.csv` 可作为第二阶段扩展目标：演示多数据集字段映射与融合能力。
- `naukri_com-job_sample.csv` 与 `job_salary_prediction_dataset.csv` 不建议纳入本项目。


---

## 二、项目总体定位与核心价值

### 2.1 产品定位

**本项目定位：桌面端「数据工程师岗位专题分析可视化系统」**

这不是一个泛行业的所有岗位都管的巨型 BI 平台，而是一个主题聚焦、数据真实、分析深入、AI 可解释的桌面端数据分析应用。它以美国 Data Engineer 及相关岗位为切入点，帮助用户快速理解：
- 哪些城市数据工程师需求最旺？
- 不同岗位级别（Junior / Senior / ML Engineer）的薪资差异？
- 哪些技能（SQL、Python、Spark、AWS、Azure）最受欢迎且与高薪相关？
- 公司规模、行业、评分如何影响薪资？

### 2.2 核心价值

1. **真实数据驱动**：基于 2,500+ 条 Glassdoor 真实招聘记录，而非模拟数据。
2. **桌面端原生体验**：Tauri 2 打包的桌面应用，启动快、交互流畅、无需浏览器部署。
3. **多维联动分析**：城市、岗位、技能、公司规模等多维度筛选器联动，图表实时响应。
4. **AI 受控解读**：内嵌 Kimi AI 助手，能基于当前筛选条件和图表结果生成数据解读，而非泛泛聊天。

### 2.3 课程展示亮点

- **技术栈现代**：Tauri + Vue 3 + TypeScript + FastAPI + DuckDB，体现前后端分离与桌面端开发能力。
- **数据处理完整**：从原始 CSV 导入到清洗到结构化入库到聚合查询到可视化，展现完整数据工程链路。
- **图表丰富且主题聚焦**：不做所有图表都塞进去的堆砌，而是围绕 Data Engineer 岗位做有逻辑的分析叙事。
- **AI 助手务实落地**：AI 不是聊天玩具，而是解释当前图表、总结筛选结果、推荐下一步分析的数据分析助手。

### 2.4 为什么适合做成桌面端

- 数据集为本地 CSV，无需云端数据库和复杂部署。
- DuckDB 作为本地分析引擎，天然适合桌面端场景（轻量、零配置、高性能）。
- 桌面端打包后可直接在课堂电脑上运行演示，摆脱网络环境和服务器依赖。
- Tauri 的体积小、启动快，展示体验远优于需要部署的 Web Demo。

---

## 三、技术栈分析与推荐结论

### 3.1 方案对比

#### 方案 A（主方案）：Tauri 2 + Vue 3 + TypeScript + Vite + Element Plus + ECharts + Python(FastAPI) + pandas + DuckDB + Kimi API

**优势：**
- 前端现代化：Vue 3 + TypeScript + Element Plus 提供企业级 UI 组件和类型安全。
- 图表能力顶尖：ECharts 支持柱状图、箱线图、Treemap、热力图、地理坐标等复杂可视化。
- 桌面端轻量化：Tauri 2 基于系统 WebView，打包体积通常小于 10MB，远小于 Electron。
- 后端分析能力强：Python + FastAPI + pandas + DuckDB 组合是数据科学黄金搭档，SQL 查询性能高。
- 数据层完整：DuckDB 不只是内存 DataFrame，它提供真正的 SQL 分析引擎和持久化能力，课程项目中更能体现工程完整性。

**劣势/成本：**
- 需要同时维护前端（Vue）和后端（FastAPI），联调成本略高于纯 Python GUI。
- 需要了解 Tauri 的进程通信（HTTP / IPC）。

#### 方案 B：Electron + Vue/React + Node.js + Python + Kimi API

**优势：**
- 前端生态与 Tauri 类似，Electron 更成熟，资料更多。

**劣势：**
- 打包体积巨大（通常大于 100MB），课堂演示拷贝和启动体验差。
- 内存占用高。
- 相比 Tauri 无明显不可替代优势，但体积和性能劣势明显。

#### 方案 C：PySide6 / PyQt + Python 全栈 + Kimi API

**优势：**
- 纯 Python 技术栈，无需学习 Vue/TypeScript。
- 前后端在同一进程，通信简单。

**劣势：**
- 图表能力弱：PySide6 自带图表（QChart）功能有限，样式老旧，难以做出 ECharts 级别的交互效果。
- UI 开发效率低：相比 Vue + Element Plus 的声明式组件，Qt 的 UI 代码量大、样式调整困难。
- 桌面端打包复杂：PyInstaller 打包 Python 应用常遇到依赖兼容、体积大、启动慢的问题。
- 不适合现代可视化分析系统的高频图表联动和筛选交互。

#### 不推荐方案：Tkinter

**原因：**
- 组件库陈旧，无法做出美观的现代化界面，课程展示效果极差。
- 几乎无内置图表能力，需要依赖外部库（如 Matplotlib 嵌入 Canvas），交互性和响应性不足。
- 不支持现代前端工程化（组件化、状态管理、路由），项目结构混乱，扩展性差。

### 3.2 推荐结论

| 方案 | 推荐度 | 适用场景 |
|------|-------|---------|
| 方案 A：Tauri + Vue + FastAPI + DuckDB | 强烈推荐（主方案） | 本项目首选，展示效果最好，技术最现代 |
| 方案 B：Electron + Node.js + Python | 备选 | 团队已熟悉 Electron 时可选 |
| 方案 C：PySide6 / PyQt | 备选 | 极短时间且只做极简功能时可选 |
| Tkinter | 不推荐 | 不适合现代可视化分析系统 |

**为什么 DuckDB 比只用 pandas 不落库更适合：**
- DuckDB 提供标准 SQL 接口，便于后端 API 编写聚合查询，无需在前端传输大量 DataFrame 数据。
- 支持数据持久化，应用重启后无需重新导入和清洗 CSV。
- 查询性能接近列式数据库，可支撑 AI 助手的只读 SQL 查询需求。
- 课程项目中使用 DuckDB 能体现数据库加分析引擎的工程思维，比纯内存处理更有说服力。

---

## 四、数据建模与清洗方案

### 4.1 基于 DataEngineer.csv 的清洗后数据模型

#### 主表：jobs_cleaned

存储清洗后的岗位核心信息，是全部分析页面的数据源。

| 字段名 | 类型 | 来源字段 | 说明 |
|-------|------|---------|------|
| `id` | INTEGER PK | 自增 | 主键 |
| `job_title` | VARCHAR | `Job Title` | 原始岗位名称 |
| `job_title_cleaned` | VARCHAR | `Job Title` | 清洗后的岗位级别/分类 |
| `salary_min` | INTEGER | `Salary Estimate` | 薪资下限（千美元/年） |
| `salary_max` | INTEGER | `Salary Estimate` | 薪资上限（千美元/年） |
| `salary_avg` | INTEGER | 计算 | `(salary_min + salary_max) / 2` |
| `job_description` | TEXT | `Job Description` | 原始岗位描述 |
| `company_name` | VARCHAR | `Company Name` | 公司名称 |
| `company_rating` | FLOAT | `Rating` | 公司评分，-1 转为 NULL |
| `location_city` | VARCHAR | `Location` | 城市名（如 Houston） |
| `location_state` | VARCHAR | `Location` | 州缩写（如 TX） |
| `company_size` | VARCHAR | `Size` | 公司规模 |
| `company_founded` | INTEGER | `Founded` | 成立年份，-1 转为 NULL |
| `ownership_type` | VARCHAR | `Type of ownership` | 所有制类型 |
| `industry` | VARCHAR | `Industry` | 行业 |
| `sector` | VARCHAR | `Sector` | Sector |
| `revenue` | VARCHAR | `Revenue` | 公司营收区间 |
| `easy_apply` | BOOLEAN | `Easy Apply` | 是否快速申请 |
| `created_at` | TIMESTAMP | 系统生成 | 导入时间 |

#### 技能关联表：job_skills

从 `Job Description` 中提取结构化技能标签，支撑技能分析页面。

| 字段名 | 类型 | 说明 |
|-------|------|------|
| `id` | INTEGER PK | 主键 |
| `job_id` | INTEGER FK | 关联 `jobs_cleaned.id` |
| `skill_name` | VARCHAR | 技能名称（如 Python, SQL, AWS） |
| `skill_category` | VARCHAR | 技能大类（如 Programming, Cloud, Database） |

**技能提取策略（MVP 版）：**
- 基于预定义技能词典做关键词匹配（不依赖 NLP 模型，确保可控性）。
- 示例技能词典：
  - 编程语言：Python, SQL, Java, Scala, R
  - 大数据：Spark, Hadoop, Kafka, Airflow
  - 云平台：AWS, Azure, GCP
  - 数据库：PostgreSQL, MySQL, MongoDB, Redis
  - BI/可视化：Tableau, PowerBI, Looker
  - 其他：ETL, Docker, Kubernetes, Git, Linux
- 匹配方式：不区分大小写，要求在 JD 中作为独立词出现（避免 `Java` 匹配 `JavaScript`）。
- 第一版不追求 100% 覆盖率，覆盖 Top 15-20 个高频技能即可。

#### 分析缓存表：analysis_cache（第二阶段可选）

| 字段名 | 类型 | 说明 |
|-------|------|------|
| `id` | INTEGER PK | 主键 |
| `cache_key` | VARCHAR | 查询标识（如 `salary_by_city`） |
| `cache_value` | JSON | 聚合结果 JSON |
| `updated_at` | TIMESTAMP | 更新时间 |

**MVP 说明：** 第一版数据量仅 2,528 条，DuckDB 聚合查询在毫秒级完成，暂不需要此表。

#### AI 对话历史表：ai_chat_history（可选）

| 字段名 | 类型 | 说明 |
|-------|------|------|
| `id` | INTEGER PK | 主键 |
| `session_id` | VARCHAR | 会话标识 |
| `role` | VARCHAR | `user` / `assistant` |
| `content` | TEXT | 消息内容 |
| `context_filters` | JSON | 当前筛选条件快照 |
| `created_at` | TIMESTAMP | 时间戳 |

**MVP 说明：** 第一版可不做持久化对话历史，仅保留当前会话的内存历史。

### 4.2 核心清洗逻辑详细设计

#### 薪资字段清洗

**原始格式示例：**
- `$80K-$150K (Glassdoor est.)`
- `$82K-$130K(Employer est.)`

**清洗规则：**
1. 正则提取：`\$(\d+)K-\$(\d+)K`
2. 单位统一为千美元/年（原始数值直接存，如 80 代表 80,000美元/年）。
3. `salary_avg = (salary_min + salary_max) / 2`
4. 结果验证：100% 成功提取（经测试）。

#### 城市字段清洗

**原始格式：** `Houston, TX`

**清洗规则：**
1. 按逗号分割，第一部分为城市，第二部分为州（去除首尾空格）。
2. 对于异常值（如 `Remote` 或 `United States`），统一标记为 `location_city = 'Other'`，`location_state = NULL`。

#### 学历字段处理

`DataEngineer.csv` 没有独立的学历字段，学历信息隐藏在 `Job Description` 长文本中。

**MVP 策略：**
- 第一版不强做学历分析页面（因为 JD 中提取学历的准确率不稳定，且样本中很多 JD 未明确要求学历）。
- 如必须做，可通过关键词匹配从 JD 中提取：
  - `Bachelor's degree` / `BS` / `BA` -> Bachelor
  - `Master's degree` / `MS` / `MSc` / `MBA` -> Master
  - `PhD` / `Doctorate` -> PhD
- 明确建议：学历分析页面在第一版弱化或不做，避免为了做页面而强行提取低质量字段。

#### 经验字段处理

同理，`DataEngineer.csv` 没有独立经验年限字段，经验要求也分散在 JD 中。

**MVP 策略：**
- 第一版不强做经验年限分析。
- 如需做，可尝试从 JD 中提取类似 `3+ years`、`5-7 years` 的文本，但准确率有限。
- 更务实的做法：用 `job_title_cleaned` 作为经验/级别的代理变量（Junior / Mid / Senior / Staff / Principal）。

#### 岗位级别分类

基于岗位名称中的关键词，映射到以下级别：

| 原始关键词 | 清洗后级别 |
|-----------|-----------|
| `Senior`, `Sr.` | Senior |
| `Staff`, `Principal`, `Lead` | Lead/Principal |
| `Manager`, `Director` | Management |
| `Machine Learning`, `ML` | ML Engineer |
| `Data Warehouse`, `BI` | DW/BI Engineer |
| `Software Engineer`（非 Data） | Software Engineer |
| 仅含 `Data Engineer` | Data Engineer |
| `Junior`, `Jr.`, `Associate` | Junior |
| 其他含 `Data` 和 `Engineer` | Data Engineer (Other) |

#### 异常值与缺失值处理

| 字段 | 异常/缺失处理 |
|------|--------------|
| `Rating` | `-1` -> `NULL` |
| `Size` | `-1`, `Unknown` -> `NULL` |
| `Founded` | `-1` -> `NULL` |
| `Competitors` | 第一版不导入主表 |
| `Headquarters` | 第一版可保留但不做分析重点 |
| 重复记录 | 基于 `Company Name + Job Title + Location` 去重 |

#### 写入 DuckDB 流程

```
CSV 读取 (pandas) 
  -> 字段清洗与标准化 
  -> JD 技能提取 
  -> 写入 DuckDB (jobs_cleaned 表 + job_skills 表)
```

**MVP 数据写入策略：**
- 后端提供 `POST /api/import/csv` 接口。
- 用户在前端上传 CSV，后端用 pandas 读取并清洗，再用 `duckdb.execute("INSERT INTO ...")` 写入。
- 导入完成后返回记录数和清洗摘要（如解析了多少条薪资、提取了多少个技能标签）。

### 4.3 字段优先级与扩展策略

**第一阶段必须纳入的字段（MVP）：**
- `Job Title` -> `job_title`, `job_title_cleaned`
- `Salary Estimate` -> `salary_min`, `salary_max`, `salary_avg`
- `Location` -> `location_city`, `location_state`
- `Company Name`, `Rating`, `Size`, `Industry`, `Sector`
- `Job Description` -> 技能提取

**第一阶段暂不处理或弱化的字段：**
- `Founded`（可保留但页面不重点展示）
- `Headquarters`（低分析价值）
- `Revenue`（可先保留，看板页做简单分布）
- `Competitors`（直接丢弃）
- `Easy Apply`（可做简单饼图，非核心）
- 学历、经验（基于 JD 提取难度大，准确率不稳，MVP 不做专门页面）

**第二阶段可扩展的字段/能力：**
- 引入 `job_market.csv` 作为第二数据源，做多数据集字段映射与融合演示。
- 基于更完整的技能词典扩展 `job_skills` 表。
- 增加 `analysis_cache` 表缓存复杂聚合。


---

## 五、核心数据分析主题规划

基于 `DataEngineer.csv` 的字段支撑能力，本项目最值得做的分析主题如下：

### 5.1 最值得做的 6 个核心主题（按优先级排序）

| 优先级 | 分析主题 | 支撑字段 | 推荐图表 | 课程展示价值 |
|-------|---------|---------|---------|------------|
| 1 | 城市招聘热度与薪资对比 | `location_city`, `location_state`, `salary_avg` | 柱状图 | 高，直观体现地域差异 |
| 2 | 岗位级别薪资分布 | `job_title_cleaned`, `salary_min`, `salary_max` | 箱线图、分组柱状图 | 高，体现级别差异 |
| 3 | 热门技能排行与技能-薪资关联 | `job_skills.skill_name`, `salary_avg` | 柱状图、热力图 | 高，技能是数据工程核心 |
| 4 | 公司特征对薪资的影响 | `company_size`, `industry`, `sector`, `company_rating`, `salary_avg` | 分组柱状图、Treemap | 中-高，体现商业洞察 |
| 5 | 岗位总量与结构概览 | `job_title_cleaned`, `industry`, `sector` | 饼图、环形图、Treemap | 中，适合首页总览 |
| 6 | 薪资区间分布 | `salary_avg`, `salary_min`, `salary_max` | 直方图、箱线图 | 中，体现市场整体水平 |

### 5.2 可以弱化或后置的主题

| 主题 | 原因 |
|------|------|
| 学历要求分布 | `DataEngineer.csv` 无独立学历字段，JD 提取准确率不稳定 |
| 经验要求分布 | 同上，无独立经验字段 |
| 发布时间趋势分析 | 数据集中无 `post_date` 字段，无法做时间序列分析 |
| 公司竞争对手分析 | `Competitors` 字段质量差，大量 -1 |

### 5.3 不建议做的主题

| 主题 | 原因 |
|------|------|
| 全国/全球热力地图 | 数据仅覆盖美国城市，且缺少经纬度，无法做标准地图；可用城市柱状图替代 |
| 公司营收与薪资回归分析 | 样本量 2,528 做回归分析统计学意义不足，且 `Revenue` 为区间文本 |
| AI 预测未来薪资走势 | 无时间序列数据，且课程项目不应过度承诺预测能力 |

---

## 六、页面结构与图表设计

### 6.1 页面结构设计（共 8 个页面）

```
首页总览（Dashboard）
数据导入页（Import）
城市分析页（City Analysis）
薪资分析页（Salary Analysis）
技能分析页（Skills Analysis）
公司分析页（Company Analysis）
AI 智能分析助手页（AI Assistant）
系统设置页（Settings）
```

### 6.2 各页面详细设计

#### 1. 首页总览（Dashboard）

**页面目标：** 让用户在 10 秒内了解数据全貌。

**核心模块：**
- 顶部 KPI 卡片：岗位总数、平均薪资、覆盖城市数、覆盖公司数
- 岗位级别分布：环形图
- 热门城市 TOP 10：横向柱状图
- 热门技能 TOP 10：横向柱状图
- 薪资分布直方图

**推荐图表：** Element Plus 的 Statistic 卡片 + ECharts 环形图、横向柱状图、直方图。

**交互：** 点击 KPI 卡片或图表可下钻到对应详细页面。

**AI 解读入口：** 页面右上角放置 AI 总结当前看板按钮。

#### 2. 数据导入页（Import）

**页面目标：** 支持用户导入本地 CSV 并完成清洗入库。

**核心模块：**
- 文件拖拽上传区
- 字段映射预览表（显示原始字段名到系统字段名）
- 清洗日志/摘要（成功导入数、薪资解析数、技能提取数、异常提示）
- 重新导入按钮

**交互：** 上传后自动解析 CSV 结构，展示前 5 行预览，用户确认后执行清洗入库。

**MVP 说明：** 第一版默认字段映射已针对 `DataEngineer.csv` 预配置，用户上传后无需手动调整。

#### 3. 城市分析页（City Analysis）

**页面目标：** 分析不同城市的岗位热度与薪资水平。

**核心模块：**
- 顶部筛选器：州（State）多选下拉框
- 左侧：城市岗位数量 TOP 15 柱状图
- 右侧：城市平均薪资 TOP 15 柱状图
- 下方：城市-岗位级别交叉热力图（可选，视开发进度）

**推荐图表：** 分组柱状图（对比岗位数 vs 平均薪资）、横向柱状图。

**为什么不推荐地图/气泡图：**
- `DataEngineer.csv` 只有城市名和州名，没有经纬度数据。
- 做美国地图需要额外引入 GeoJSON 地图数据，并做城市名到坐标的映射，开发成本高。
- 替代方案：用排序后的柱状图展示城市数据，信息密度更高，实现更简单，展示效果同样清晰。

**联动筛选：** 选择某个州后，城市图表只显示该州的城市。

**AI 解读入口：** AI 解释当前城市薪资差异。

#### 4. 薪资分析页（Salary Analysis）

**页面目标：** 多维度拆解薪资差异。

**核心模块：**
- 筛选器：岗位级别、城市、公司规模、行业
- 薪资分布箱线图（按岗位级别分组）
- 薪资分布直方图（整体）
- 不同公司规模的平均薪资对比柱状图
- 不同行业的平均薪资对比柱状图（TOP 10 行业）

**推荐图表：** 箱线图（展示薪资分布和异常值）、分组柱状图、直方图。

**为什么推荐箱线图：**
- 薪资是区间数据（`salary_min` 到 `salary_max`），箱线图能同时展示中位数、四分位数、极值，比单一平均值更能反映真实分布。

**联动筛选：** 所有图表响应同一组筛选器。

**AI 解读入口：** AI 分析当前筛选条件下的薪资特征。

#### 5. 技能分析页（Skills Analysis）

**页面目标：** 展示技能热度与技能-薪资关联。

**核心模块：**
- 筛选器：岗位级别
- 热门技能 TOP 15 柱状图（岗位数量）
- 技能平均薪资对比柱状图
- 技能-岗位级别交叉矩阵（热力图）

**推荐图表：** 横向柱状图、分组柱状图、热力图。

**为什么不推荐词云：**
- 词云的信息密度低，无法精确比较技能频率。
- 课程项目的核心是数据分析，柱状图和热力图能提供更精确的量化对比。
- 词云更适合做 PPT 装饰，不适合做分析页面的主图表。

**联动筛选：** 选择不同岗位级别，技能排行随之更新。

**AI 解读入口：** AI 解读当前热门技能与薪资关系。

#### 6. 公司分析页（Company Analysis）

**页面目标：** 从公司特征角度分析岗位分布。

**核心模块：**
- 公司规模分布：饼图/环形图
- 行业分布 TOP 10：横向柱状图
- Sector 分布：Treemap
- 公司评分 vs 平均薪资：散点图或分组柱状图

**推荐图表：** Treemap（Sector 层级）、环形图、横向柱状图。

**为什么推荐 Treemap：**
- `Sector` 与 `Industry` 存在层级关系（如 Sector = Information Technology，Industry = Computer Hardware and Software），Treemap 能直观展示层级占比。

**AI 解读入口：** AI 总结公司特征对岗位的影响。

#### 7. AI 智能分析助手页（AI Assistant）

**页面目标：** 提供一个受控的数据分析对话界面。

**核心模块：**
- 聊天对话窗口（用户提问 + AI 回答）
- 快捷问题按钮（如当前平均薪资是多少、热门技能有哪些、解释城市薪资差异）
- 上下文提示条（显示 AI 当前参考的筛选条件）
- 解释当前图表快捷入口（从其他页面跳转时携带 chart_id）

**交互：**
- 用户可自然语言提问。
- AI 回答底部显示参考依据（如基于城市 = New York, Houston 的数据）。

#### 8. 系统设置页（Settings）

**页面目标：** 管理后端配置和 API Key。

**核心模块：**
- Kimi API Key 配置（输入框，密文显示）
- AI 模型配置（默认 `kimi-k2.5`，只读或下拉选择）
- 数据重置按钮（清空 DuckDB）
- 关于/版本信息

**MVP 说明：** 第一版设置页尽量简化，核心是把 API Key 配置做进去。

---

## 七、AI 智能分析助手可行性分析（重点）

### 7.1 AI 助手是否可行

**结论：完全可行，且非常适合作为课程项目加分项。**

- 技术可行性：Kimi API（`kimi-k2.5`）具备强大的中文/英文理解和总结能力，通过 FastAPI 后端代理调用实现简单。
- 复杂度可控：MVP 版无需复杂智能体框架（如 LangChain、AutoGen），只需设计好 prompt 和数据上下文注入即可。
- 课程展示价值高：AI 助手是当前技术热点，一个能解释图表、能总结数据的受控助手远好于一个只能聊天的泛机器人。

### 7.2 AI 助手的正确定位

**最推荐定位：受控型数据分析助手。**

**为什么不推荐泛聊天机器人：**
- 泛聊天机器人容易脱离数据胡说，且无法体现项目的数据分析核心价值。
- 课程项目时间有限，不需要做开放域问答。

**为什么不推荐基于工具调用的复杂代理（Agent）：**
- 工具调用框架（Function Calling）虽然能力强，但调试成本高，prompt 设计复杂。
- 对于 2,500 条数据的分析场景，直接由后端读取聚合数据再传给 LLM 总结，比让 LLM 自己调用工具更简单、更可控。

**推荐路径：**
```
用户提问 -> 后端识别意图 -> 调用只读数据接口获取聚合结果 -> 将结果注入 Prompt -> Kimi 生成自然语言回答
```

### 7.3 AI 助手适合承担哪些职责

**第一版必须做的职责（MVP）：**
1. 解释当前图表：用户点击 AI 解释，后端取图表聚合数据，Kimi 生成 2-3 句话的解读。
2. 回答基于数据的事实性问题：如平均薪资最高的城市是哪个、Python 和 SQL 哪个更热门。
3. 基于筛选条件生成数据摘要：如当前筛选了 Senior 岗位，请总结一下薪资和技能特点。

**第二版可扩展的职责：**
1. 自动生成简短分析报告（Markdown 格式）。
2. 推荐下一步分析方向（如建议查看 Houston 的薪资分布）。

**不建议做的职责：**
1. 联网搜索外部就业新闻（偏离项目数据核心）。
2. 让 AI 任意执行 SQL（安全风险，且容易出错）。
3. 让 AI 直接修改图表配置（增加前后端交互复杂度，且价值不高）。
4. 脱离数据做职业规划建议（如我应该学 Python 还是 Java，这类回答主观性强，容易偏离数据）。


### 7.4 Kimi API 的工程接入设计

**已知条件确认：**
- Client 初始化：`OpenAI(api_key="...", base_url="https://api.moonshot.cn/v1")`
- **模型名不在 client 初始化时传入**，而是在后续 `chat.completions.create(...)` 请求时传入。
- 模型名固定为 `kimi-k2.5`。
- 必须通过 FastAPI 后端代理调用，前端绝不能暴露 API Key。

**设计结论：**
- `kimi-k2.5` 应作为后端配置项（如环境变量或配置文件），不硬编码在 client 初始化逻辑中。
- 后端统一封装 `ai_service` 模块，负责所有与 Kimi API 的交互。

**推荐工程实现：**

1. **单独封装 `ai_service`**
   - 模块路径建议：`backend/services/ai_service.py`
   - 职责：初始化 OpenAI client、管理模型配置、封装 `chat_completion()` 方法、处理异常和日志。

2. **模型名写入后端配置项**
   ```python
   # backend/config.py
   KIMI_API_KEY = os.getenv("KIMI_API_KEY")
   KIMI_BASE_URL = "https://api.moonshot.cn/v1"
   KIMI_MODEL = "kimi-k2.5"
   ```

3. **统一 prompt 模板管理**
   - 将不同场景的 prompt 模板集中管理，如：
     - `prompts/chart_explain.txt`
     - `prompts/data_summary.txt`
     - `prompts/fact_qa.txt`
   - MVP 版可在 Python 代码中用字符串常量管理，无需引入复杂模板引擎。

4. **对话历史裁剪**
   - 第一版建议只保留最近 5-8 轮对话历史，避免 token 消耗过高。
   - 历史不持久化到数据库，仅存于内存或前端状态。

5. **流式输出**
   - 推荐实现流式输出（`stream=True`），提升用户体验，让 AI 回答像打字一样逐字出现。
   - FastAPI 可通过 `StreamingResponse` 将流转发给前端。

6. **错误处理、日志记录、成本控制**
   - 对 Kimi API 调用加 `try/except`，捕获超时、配额不足、网络异常等错误。
   - 记录每次调用的 token 估算量（或至少记录请求/响应字数）。
   - MVP 阶段可设置单条回答最大 token 限制（如 1024 tokens），控制成本。

7. **请求超时与重试机制**
   - 设置请求超时为 30-60 秒。
   - MVP 版可不做自动重试，但需在异常时返回友好提示（如 AI 服务暂时不可用，请稍后再试）。

8. **将筛选条件、图表信息、统计摘要注入 AI 请求**
   - 每次调用 Kimi 时，在 system prompt 中注入当前数据上下文，例如：
     ```
     你是一位数据分析助手。当前用户查看的数据集包含 2,528 条数据工程师岗位记录。
     当前筛选条件：城市 = [New York, Houston]，岗位级别 = [Senior]。
     用户的问题是：...
     ```
   - 对于图表解释，将图表的聚合数据以 JSON 或 Markdown 表格形式传入 prompt。

### 7.5 AI 如何基于数据回答，而不是乱答

**核心原则：AI 不直接访问数据库或 CSV，而是通过后端受控接口获取预计算的聚合数据。**

推荐设计的受控接口/工具：

| 接口/工具名 | 职责 | MVP 优先级 |
|-----------|------|-----------|
| `get_schema()` | 返回当前数据表结构和字段说明 | 低（可硬编码在 prompt 中） |
| `get_filter_state()` | 返回当前用户选择的筛选条件 | 中 |
| `get_dashboard_summary()` | 返回首页 KPI 的聚合摘要 | 高 |
| `get_chart_data(chart_id, filters)` | 返回指定图表的聚合数据 | 高 |
| `run_readonly_sql(sql)` | 执行只读 SQL 并返回结果 | 低（MVP 可不做） |
| `explain_chart(chart_id)` | 取图表数据并生成解读 prompt | 高 |
| `generate_report_summary(filters)` | 基于当前筛选生成报告摘要 | 中 |

**MVP 数据访问策略：**
- 不实现 `run_readonly_sql`，而是将常见分析问题映射为后端预定义的 SQL 查询函数。
- 例如：用户问平均薪资最高的城市 -> 后端直接执行 `SELECT location_city, AVG(salary_avg) ... GROUP BY location_city ORDER BY ... LIMIT 5`，将结果传给 Kimi。
- 这样既能保证 SQL 只读，又能避免 AI 生成错误 SQL。

**如何限制 SQL 只读（如果第二阶段需要）：**
- 在后端执行 SQL 前，检查 SQL 字符串是否包含 `INSERT`、`UPDATE`、`DELETE`、`DROP`、`ALTER`、`CREATE` 等关键字。
- 使用 DuckDB 的只读连接模式（`read_only=True`）打开数据库。
- 优先使用预定义查询模板，而非开放 SQL 输入。

**如何让 AI 在回答中体现依据：**
- 在 system prompt 中明确要求：请在回答末尾以引用形式说明数据来源（如基于 2,528 条记录，筛选条件为 Senior 岗位）。
- 前端在 AI 回答底部展示一个小标签：参考了当前筛选条件：城市=TX, NY。

### 7.6 AI 助手 MVP 最小可行版本

**AI 助手 MVP 设计：**

1. ** explain-chart 流程：**
   - 用户在任意分析页面点击 AI 解释当前图表。
   - 前端将 `chart_id` 和当前 `filters` 发送到后端 `POST /api/ai/explain-chart`。
   - 后端调用 `chart_service` 获取该图表的聚合数据。
   - 后端将数据格式化为 Markdown 表格，注入 prompt，调用 Kimi API。
   - 返回自然语言解读（2-4 句话）。

2. **chat 流程（事实问答）：**
   - 用户在 AI 助手页输入问题。
   - 后端通过简单的关键词匹配识别意图（如含平均薪资、最高、最低 -> 薪资类查询；含技能、热门 -> 技能类查询）。
   - 调用对应的 `query_service` 预定义函数获取聚合结果。
   - 将结果注入 prompt，调用 Kimi API。
   - 返回自然语言回答。

3. **summary 流程：**
   - 用户点击 AI 总结当前看板。
   - 后端调用 `dashboard_service` 获取首页 KPI 和 TOP 5 城市/技能的摘要。
   - 注入 prompt 后由 Kimi 生成一段 100-200 字的总结。

**第一版必须做什么：**
- 后端封装 `ai_service`，统一调用 Kimi API。
- 实现 explain-chart 接口（至少支持 2-3 个核心图表）。
- 实现基于预定义查询的 chat 接口（至少支持薪资、城市、技能三类事实问答）。
- 流式输出支持。

**第二版可以做什么：**
- 扩展支持更多图表的 AI 解释。
- 增加对话历史持久化。
- 增加自动生成简短报告的功能。

**哪些 AI 能力不建议做：**
- 让 AI 自己写 SQL。
- 让 AI 调用外部 API 或联网搜索。
- 让 AI 修改图表配置或筛选条件。
- 开放域闲聊。

---

## 八、系统架构与模块拆分

### 8.1 整体架构

```
+-------------------+      HTTP/REST      +---------------------+
|   桌面容器层      |  <---------------->  |    后端 API 层      |
|   Tauri 2         |                     |   FastAPI (Python)  |
|  (Rust + WebView) |                     +----------+----------+
+-------------------+                                |
         ^                                           |
         | IPC / HTTP                                |
         v                                           v
+-------------------+                      +---------------------+
|   前端展示层      |                      |    数据分析层       |
|  Vue 3 + TS     |                      |  pandas + DuckDB    |
|  Element Plus   |                      +----------+----------+
|  ECharts        |                                 |
|  Pinia          |                                 v
+-------------------+                      +---------------------+
                                           |    AI 服务层        |
                                           |  ai_service         |
                                           |  -> Kimi API        |
                                           +---------------------+
```

### 8.2 各层职责

| 层级 | 技术 | 职责 |
|------|------|------|
| 桌面容器层 | Tauri 2 | 提供桌面窗口、菜单、系统托盘、本地文件访问、前后端进程管理 |
| 前端展示层 | Vue 3 + TS + Element Plus + ECharts | 页面渲染、图表绘制、筛选器交互、状态管理、路由切换 |
| 后端 API 层 | FastAPI | 接收前端请求、路由分发、参数校验、异常处理、响应序列化 |
| 数据分析层 | pandas + DuckDB | CSV 读取、数据清洗、结构化存储、聚合查询、统计计算 |
| AI 服务层 | Python `openai` SDK | 封装 Kimi API 调用、prompt 管理、流式输出、错误处理 |

### 8.3 Python 与 DuckDB 的职责

- **Python（FastAPI）**：是整个系统的数据与智能中枢。
  - 负责数据导入、清洗、入库。
  - 负责所有聚合查询和统计计算。
  - 负责代理调用 Kimi API，前端不直接触碰 AI。
- **DuckDB**：是本地数据库与分析引擎。
  - 存储清洗后的 `jobs_cleaned` 和 `job_skills`。
  - 支撑所有图表的后端 SQL 查询。
  - 为 AI 助手提供只读数据访问基础。

### 8.4 推荐模块拆分

建议后端按以下模块组织：

```
backend/
├── main.py                 # FastAPI 入口
├── config.py               # 配置项（Kimi model, API key, DB path）
├── routers/
│   ├── import_router.py    # 数据导入 API
│   ├── dataset_router.py   # 数据集 inspection API
│   ├── chart_router.py     # 图表数据 API
│   ├── ai_router.py        # AI 助手 API
│   └── settings_router.py  # 系统设置 API
├── services/
│   ├── import_service.py   # CSV 读取、清洗、写入 DuckDB
│   ├── clean_service.py    # 字段清洗逻辑（薪资、城市、岗位级别）
│   ├── dataset_service.py  # 数据集概览、schema、质量检查
│   ├── query_service.py    # DuckDB SQL 查询封装
│   ├── chart_service.py    # 各图表的聚合查询逻辑
│   ├── ai_service.py       # Kimi API 封装、prompt 管理
│   └── skill_extractor.py  # JD 技能提取逻辑
├── models/
│   └── schemas.py          # Pydantic 模型
├── db/
│   └── duckdb_conn.py      # DuckDB 连接管理
└── prompts/
    ├── chart_explain.txt   # 图表解释 prompt
    ├── data_summary.txt    # 数据摘要 prompt
    └── fact_qa.txt         # 事实问答 prompt
```

**各模块职责边界：**
- `import_service`：只负责从 CSV 到 DuckDB 的导入流程。
- `clean_service`：只负责字段清洗（解耦业务逻辑）。
- `dataset_service`：负责数据集元信息和质量报告。
- `query_service`：负责所有 DuckDB 查询，其他模块不直接写 SQL。
- `chart_service`：负责为各页面组装图表数据，可调用 `query_service`。
- `ai_service`：负责所有 Kimi API 交互，不触碰数据库。
- `skill_extractor.py`：负责 JD 文本到技能标签的提取。

---

## 九、API 规划

### 9.1 核心 API 列表

#### MVP 必须接口

| 方法 | 路径 | 职责 | 输入 | 输出 |
|------|------|------|------|------|
| POST | `/api/import/csv` | 上传并导入 CSV | `file: UploadFile` | 导入摘要（记录数、解析数、异常） |
| GET | `/api/datasets/inspect` | 查看当前数据集概况 | - | 表列表、记录数、字段列表 |
| GET | `/api/dashboard/summary` | 获取首页 KPI 数据 | `filters: JSON` | 岗位总数、平均薪资、城市数、公司数、TOP 城市/技能/岗位级别 |
| GET | `/api/charts/salary-by-level` | 岗位级别薪资分布 | `filters: JSON` | 箱线图数据 |
| GET | `/api/charts/salary-by-city` | 城市薪资对比 | `filters: JSON` | 柱状图数据 |
| GET | `/api/charts/skills-ranking` | 技能排行 | `filters: JSON` | 柱状图数据 |
| GET | `/api/charts/company-overview` | 公司特征概览 | `filters: JSON` | Treemap / 饼图数据 |
| POST | `/api/ai/explain-chart` | AI 解释图表 | `chart_id`, `filters` | AI 解读文本（流式） |
| POST | `/api/ai/chat` | AI 对话 | `message`, `history`, `filters` | AI 回答文本（流式） |
| GET | `/api/settings` | 获取当前配置 | - | model, api_key_masked |
| POST | `/api/settings` | 更新配置 | `api_key` | 更新结果 |
| POST | `/api/reset` | 重置数据库 | - | 成功/失败 |

#### 第二阶段可选接口

| 方法 | 路径 | 职责 |
|------|------|------|
| POST | `/api/query/sql` | 执行受控只读 SQL（如高级分析需要） |
| POST | `/api/report/export` | 导出分析报告（Markdown / PDF） |
| GET | `/api/charts/trend` | 时间趋势分析（如引入带时间字段的新数据集） |

### 9.2 AI 接口与普通图表接口协作方式

```
前端页面
   |
   |---> GET /api/charts/salary-by-city  -->  chart_service  -->  DuckDB  -->  ECharts 渲染
   |
   |---> POST /api/ai/explain-chart
            |
            v
        ai_router  -->  chart_service.get_data(chart_id, filters)  -->  聚合数据
            |
            v
        ai_service  -->  组装 prompt（含聚合数据） -->  Kimi API  -->  返回解读
```

**关键设计：**
- AI 接口复用 `chart_service` 获取聚合数据，不直接查数据库。
- 这样保证了 AI 看到的永远是用户当前筛选条件下的准确数据。

### 9.3 SQL 安全与只读保证

- MVP 版不开放通用 SQL 查询接口（`POST /api/query/sql` 不做或第二阶段再做）。
- 所有查询由后端预定义函数生成，用户无法注入自定义 SQL。
- 如果第二阶段需要开放 SQL 查询：
  - 使用 SQL 关键字黑名单过滤（INSERT, UPDATE, DELETE, DROP, ALTER, CREATE, TRUNCATE）。
  - 使用 DuckDB 只读模式连接：`duckdb.connect('jobs.db', read_only=True)`。

---

## 十、分阶段开发路线

### 阶段 1：本地数据集分析与主数据集确认（当前阶段）
- **目标：** 完成四个 CSV 的分析，确定主数据集和清洗策略。
- **产出：** 本规划文档。
- **难点：** 薪资字段解析、技能提取策略、字段映射设计。
- **风险：** 数据集质量低于预期，导致分析主题受限。
- **展示物：** 数据集对比分析表、主数据集推荐结论。

### 阶段 2：技术栈确认与项目骨架搭建
- **目标：** 搭建 Tauri + Vue 3 + FastAPI 的基础工程结构。
- **产出：** 可运行的空壳桌面应用，前后端能通信。
- **难点：** Tauri 与 FastAPI 的进程启动与通信配置。
- **风险：** Windows 环境下 Rust/Tauri 编译工具链安装问题。
- **展示物：** 能打开窗口的桌面应用。

### 阶段 3：数据导入、字段映射与清洗
- **目标：** 实现 CSV 上传、解析、清洗、技能提取。
- **产出：** 后端清洗逻辑完成，能将 `DataEngineer.csv` 正确转换为结构化数据。
- **难点：** 薪资正则提取的鲁棒性、JD 技能词典设计。
- **风险：** 技能提取覆盖率低，影响技能分析页效果。
- **展示物：** 清洗后的样例数据（前 20 行）。

### 阶段 4：DuckDB 建库与基础查询
- **目标：** 建立 DuckDB 数据库，实现基础聚合查询。
- **产出：** `jobs_cleaned` 表 + `job_skills` 表，首页 KPI 查询接口可用。
- **难点：** SQL 聚合查询的正确性。
- **风险：** 无。
- **展示物：** 数据库结构和查询结果。

### 阶段 5：首页总览与基础看板
- **目标：** 完成 Dashboard 页面，展示 KPI 和核心图表。
- **产出：** 包含 4-5 个图表的首页，数据联动到后端 API。
- **难点：** ECharts 与 Vue 的集成、响应式布局。
- **风险：** 无。
- **展示物：** 可交互的首页看板。

### 阶段 6：重点分析页面
- **目标：** 完成城市分析页、薪资分析页、技能分析页、公司分析页。
- **产出：** 4 个完整分析页面，每个页面含筛选器和 2-3 个图表。
- **难点：** 跨页面筛选状态同步、图表性能优化。
- **风险：** 时间不足导致部分页面简化。
- **展示物：** 完整的分析页面组。

### 阶段 7：Kimi API 接入与 AI 助手 MVP
- **目标：** 实现 AI 解释图表、事实问答、数据摘要。
- **产出：** AI 助手页可用，explain-chart 功能至少支持 2-3 个核心图表。
- **难点：** Prompt 设计、流式输出前后端对接、成本控制。
- **风险：** Kimi API 响应慢或不稳定；API Key 未准备好导致调试阻塞。
- **展示物：** 能解释图表的 AI 助手对话界面。

### 阶段 8：导出、优化与桌面打包
- **目标：** UI 细节优化、错误处理、Tauri 桌面打包。
- **产出：** 可在 Windows 上独立运行的 `.exe` 安装包。
- **难点：** Tauri 打包体积控制、资源路径处理。
- **风险：** 打包后路径问题导致后端启动失败。
- **展示物：** 完整的桌面应用安装包。

### 开发顺序优先级

**必须先做：** 阶段 1 -> 阶段 2 -> 阶段 3 -> 阶段 4 -> 阶段 5
**可以延后：** 阶段 6 中的公司分析页、阶段 8 的导出功能
**可以砍掉（如时间紧）：** 公司分析页、报告导出、AI 对话历史持久化
**最适合保证按时完成的路线：** 1 -> 2 -> 3 -> 4 -> 5 -> 6（城市+薪资+技能三页） -> 7（explain-chart + 2 类问答） -> 8

---

## 十一、风险分析与规避建议

### 11.1 四个本地 CSV 字段不统一
- **风险：** 多数据集融合时字段映射复杂。
- **规避：** MVP 只用 `DataEngineer.csv` 一个主数据集，彻底规避融合问题。第二阶段如需融合，以 `job_market.csv` 为补充，先做字段映射表再开发。

### 11.2 薪资字段难标准化
- **风险：** 不同数据集薪资格式差异大（文本区间、整数、卢比、未披露等）。
- **规避：** 主数据集 `DataEngineer.csv` 的薪资经测试 100% 可正则提取。其余数据集第一版不使用。

### 11.3 技能字段是自由文本
- **风险：** JD 中技能提取覆盖率低、误匹配。
- **规避：** 采用预定义技能词典 + 独立词匹配策略，不依赖 NLP 模型。优先覆盖 15-20 个高频技能，确保技能分析页有足够数据展示。

### 11.4 城市字段不规范
- **风险：** `naukri` 数据集中城市名称极度混乱。
- **规避：** 不使用 `naukri` 数据集。主数据集 `DataEngineer.csv` 的城市格式统一为 `City, State`，直接 split 即可。

### 11.5 多数据集融合复杂
- **风险：** 开发时间被清洗和映射大量消耗。
- **规避：** 第一版明确放弃多数据集融合，聚焦单一主数据集做深做透。

### 11.6 地图联动复杂
- **风险：** 需要 GeoJSON 和经纬度映射，开发成本高。
- **规避：** 用排序柱状图替代地图，信息密度更高，实现更简单。

### 11.7 AI 助手容易偏离数据
- **风险：** AI 胡说、脱离数据做主观判断。
- **规避：** 设计为受控型助手，所有回答必须基于后端预计算聚合数据。System Prompt 中明确要求基于给定数据回答，不推测未知信息。

### 11.8 Kimi API 响应慢或失败
- **风险：** 课堂演示时网络波动或 API 服务异常。
- **规避：** 
  - 实现请求超时（30-60 秒）和降级提示。
  - 准备一些静态示例回答（Fallback），在 API 不可用时展示预设的解读文案，确保演示不卡壳。

### 11.9 Kimi API 成本问题
- **风险：** 频繁调用导致 API 费用超出预算。
- **规避：**
  - 限制单条回答最大 token（1024）。
  - 对话历史只保留最近 5 轮。
  - 对于简单事实问题，后端直接返回聚合数据，不经过 LLM（或只用极短的 prompt 让 LLM 润色）。

### 11.10 前后端联调复杂
- **风险：** Tauri + Vue + FastAPI 三个进程通信容易出错。
- **规避：**
  - 开发阶段让 Tauri 前端直接通过 HTTP 访问本地 FastAPI（如 `http://localhost:8000`）。
  - 联调稳定后再集成到 Tauri 的进程启动逻辑中。
  - 使用统一的 API 客户端封装（如 Axios + TypeScript 类型）。

### 11.11 桌面端打包分发困难
- **风险：** Tauri 打包后找不到后端 Python 进程或数据库文件。
- **规避：**
  - 将 FastAPI 用 PyInstaller 打包为独立可执行文件，与 Tauri 前端一起分发。
  - 数据库文件路径使用应用数据目录（`appData`），不使用相对路径。
  - Tauri 启动时自动检测并拉起 Python 后端进程。

---

## 附录 A：推荐的整个系统 MVP

### 第一版最小可行功能

**数据层：**
- [ ] 支持上传 `DataEngineer.csv` 并自动清洗入库
- [ ] DuckDB 存储 `jobs_cleaned` 和 `job_skills` 两张表
- [ ] 薪资 100% 解析成功，技能提取覆盖 Top 15 技能

**可视化层：**
- [ ] 首页 Dashboard：KPI 卡片 + 岗位级别分布 + TOP 城市 + TOP 技能 + 薪资直方图
- [ ] 城市分析页：州筛选器 + 城市岗位数/平均薪资 TOP 15 柱状图
- [ ] 薪资分析页：岗位级别/城市/公司规模/行业筛选器 + 箱线图 + 分组柱状图
- [ ] 技能分析页：岗位级别筛选器 + 热门技能柱状图 + 技能-薪资对比

**AI 层：**
- [ ] AI 解释当前图表（至少支持首页、城市、薪资、技能 4 个核心图表）
- [ ] AI 事实问答（平均薪资最高城市、热门技能对比等）
- [ ] AI 总结当前看板

**系统层：**
- [ ] 系统设置页：配置 Kimi API Key
- [ ] 数据重置功能
- [ ] Windows 桌面端可打包运行

### 第一版可以暂时不做的功能

- 公司分析页（可降级到 Dashboard 的环形图）
- 多数据集融合
- 学历/经验分析页
- 报告导出（Markdown / PDF）
- AI 对话历史持久化
- 复杂地图可视化
- 用户登录/权限管理

---

## 附录 B：推荐的 AI 助手 MVP

### 第一版必须实现

1. **explain-chart**：后端取图表聚合数据 -> Kimi 生成 2-4 句话解读。
2. **fact-qa**：后端预定义 3-5 类常见查询（薪资类、城市类、技能类）-> 取聚合结果 -> Kimi 润色回答。
3. **dashboard-summary**：取首页 KPI 和 TOP 5 数据 -> Kimi 生成 100-200 字总结。
4. **流式输出**：前后端支持 SSE / StreamingResponse。
5. **错误降级**：API 失败时返回友好提示或预设备用文案。

### 第二版再做

1. 支持更多图表的 AI 解释。
2. 自动生成简短 Markdown 报告。
3. AI 推荐下一步分析方向。
4. 对话历史持久化到 DuckDB。

### 不建议做的 AI 能力

1. 让 AI 自由执行 SQL。
2. 让 AI 联网搜索外部新闻。
3. 让 AI 修改图表配置或筛选条件。
4. 开放域闲聊（职业规划、生活建议等）。
5. 基于复杂 Agent 框架的多工具调用链。

---

## 附录 C：后续最合理的开发顺序

### 下一步立即开始（推荐顺序）

1. **搭建项目骨架**：初始化 Tauri 2 + Vue 3 + Vite 前端工程 + FastAPI 后端工程，确保前后端能通信。
2. **实现数据清洗脚本**：在 Python 后端完成 `DataEngineer.csv` -> `jobs_cleaned` / `job_skills` 的清洗流程，跑通 DuckDB 写入。
3. **开发 Dashboard 首页**：后端提供 `/api/dashboard/summary`，前端用 ECharts 绘制 KPI + 核心图表。
4. **开发城市分析页 + 薪资分析页 + 技能分析页**：逐步补齐三大核心分析页面。
5. **接入 Kimi API**：封装 `ai_service`，实现 explain-chart 和 fact-qa。
6. **系统集成与打包**：解决前后端进程启动、路径、打包问题，生成可运行的桌面应用。

### 建议的代码实现优先级

```
高优先级（先实现）：
  - FastAPI 后端骨架
  - CSV 导入 + 清洗 + DuckDB 写入
  - Dashboard API + 页面
  - 城市/薪资/技能页面 API + 页面
  - ai_service 封装 + explain-chart

中优先级（后实现）：
  - 公司分析页
  - 系统设置页
  - 数据重置
  - UI 美化

低优先级（可砍掉）：
  - 报告导出
  - 多数据集融合
  - AI 对话历史持久化
```

---

**文档结束。当前阶段已完成系统性规划，下一步可进入代码实现阶段。**
