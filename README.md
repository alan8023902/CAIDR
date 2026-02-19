# CAIDR 原型（FastAPI + Neo4j + Vue）

## 运行后端
1. 安装依赖（推荐 Python 3.10/3.11）：
   ```bash
   pip install -r requirements.txt
   ```
   如果你使用 Python 3.13，`scikit-learn` 可能需要 C++ Build Tools。
2. 启动服务：
   ```bash
   uvicorn app.main:app --reload
   ```
3. API 文档：访问 `http://127.0.0.1:8000/docs`

## Celery Worker（可选）
> 如果未安装 Celery，任务会退化为同步执行，前端依然可用。

1. 确认 `.env` 中已配置 `REDIS_URL` / `CELERY_BROKER_URL` / `CELERY_RESULT_BACKEND`。
2. 启动 Worker（Windows 建议 `-P solo`）：
   ```bash
   celery -A app.tasks.celery_app.celery_app worker -l info -P solo
   ```

## 运行前端
1. 进入 `ui` 目录：
   ```bash
   cd ui
   ```
2. 安装依赖并启动：
   ```bash
   npm install
   npm run dev
   ```

## 前端联调指引
- **接口地址**：前端默认请求 `http://127.0.0.1:8000`。
- **修改方式**：如后端端口或域名不同，请修改 `ui/src/api.js` 中的 `API_BASE`。
- **本地调试**：确保后端已启动，访问 `http://127.0.0.1:5173` 查看页面。


## Neo4j 配置（可选）
默认使用内存图模式。若需要真实 Neo4j，请设置：
- `NEO4J_URI`（如 `bolt://localhost:7687`）
- `NEO4J_USER`
- `NEO4J_PASSWORD`

## 多源真实对接（方式 A）
0. 在项目根目录创建 `.env`（复制 `.env.example`）并填写。
1. 设置多源环境变量（可多项逗号分隔）：

   ```bash
   setx GITHUB_REPOS "spring-projects/spring-boot,spring-projects/spring-framework"
   setx GITLAB_PROJECTS "group/project"
   setx JIRA_JQLS "project = DEMO AND status != Done"
   setx GIT_REPOS "https://github.com/spring-projects/spring-boot.git"
   setx SVN_REPOS "https://svn.apache.org/repos/asf/commons/proper/lang/trunk"
   setx DOC_PATHS "./docs"
   ```
2. 拉取并构图：
   ```bash
   python scripts/pull_multi_sources.py
   ```
3. 训练模型：
   ```bash
   python scripts/train_model.py
   ```

## 真实对接（公开 GitHub 示例）
> GitHub/GitLab 优先使用 `PyGithub` / `python-gitlab`，缺失时自动回退到 REST。
1. 拉取公开仓库与 Issues：

   ```bash
   python scripts/pull_real_data.py OWNER REPO
   ```
   或者设置环境变量后执行：
   ```bash
   setx GITHUB_OWNER OWNER
   setx GITHUB_REPO REPO
   python scripts/pull_real_data.py
   ```
2. 训练模型：
   ```bash
   python scripts/train_model.py
   ```

## 测试

- 单元测试与接口测试：
  ```bash
  pytest -q
  ```
- 全流程脚本：
  ```bash
  python scripts/run_full_test.py
  ```
- 导出实验数据与图表：
  ```bash
  python scripts/export_experiment_assets.py
  ```
  `run_full_test.py` 也会自动生成导出文件与图表。


## 数据与脚本
- 样例数据：`data/`
- 导入脚本：`scripts/import_sample_data.py`
- 多源拉取脚本：`scripts/pull_multi_sources.py`
- 真实拉取脚本：`scripts/pull_real_data.py`
- 训练脚本：`scripts/train_model.py`
- 指标导出脚本：`scripts/export_experiment_assets.py`
- 指标导出目录：`data/exports/`（`json/csv/xlsx`）
- 图表导出目录：`docs/figures/`（`png/svg`）



> 说明：此原型对齐文档中的模块划分与流程，便于论文演示与扩展实现。

