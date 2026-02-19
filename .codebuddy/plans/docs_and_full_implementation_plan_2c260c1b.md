---
name: docs_and_full_implementation_plan
overview: 在CAIDR工作区内生成中英文文档并制定完整功能实现计划，覆盖架构、模块实现、数据与评估、演示与交付流程。
design:
  architecture:
    framework: vue
    component: tdesign
  styleKeywords:
    - 商务简洁
    - 信息密度适中
    - 图谱可视化
    - 细微动效
    - 高级灰与品牌蓝
  fontSystem:
    fontFamily: PingFang SC
    heading:
      size: 30px
      weight: 600
    subheading:
      size: 18px
      weight: 500
    body:
      size: 14px
      weight: 400
  colorSystem:
    primary:
      - "#1E3A8A"
      - "#2563EB"
      - "#60A5FA"
    background:
      - "#F7F9FC"
      - "#FFFFFF"
      - "#0F172A"
    text:
      - "#0B1220"
      - "#475569"
      - "#FFFFFF"
    functional:
      - "#16A34A"
      - "#F59E0B"
      - "#DC2626"
      - "#0EA5E9"
todos:
  - id: explore-workspace
    content: 使用 [subagent:code-explorer] 扫描工作区并确认现有目录结构
    status: completed
  - id: full-implementation-blueprint
    content: 输出全流程实现蓝图：模块、数据流、算法、评估、部署与交付路径
    status: completed
    dependencies:
      - explore-workspace
  - id: architecture-and-data-design
    content: 完善架构分层、数据模型、图谱模型与接口清单
    status: completed
    dependencies:
      - full-implementation-blueprint
  - id: ui-ux-spec
    content: 整理控制台页面结构、交互与图表规范（论文风格）
    status: completed
    dependencies:
      - full-implementation-blueprint
  - id: docs-bilingual
    content: 在 docs/ 生成五类中英文文档与图表/UML占位
    status: completed
    dependencies:
      - architecture-and-data-design
      - ui-ux-spec
  - id: final-consistency-check
    content: 统一术语、引用格式、目录与图表占位符一致性
    status: completed
    dependencies:
      - docs-bilingual
---

## User Requirements

- 在 `docs/` 目录输出五类文档（SRS、技术设计、测试计划与报告模板、部署与用户手册、论文辅助素材），**中英文两套**，Markdown 编写并包含目录。
- “研究背景与问题陈述”段落需嵌入用户提供的图片内容要点与参考文献，引用格式采用中文论文常用格式。
- 文档中需要图表与UML占位符、算法伪代码/公式、测试用例表、命令示例、截图占位符与可复用论文段落。
- 输出一份**覆盖全流程的完整实施计划**（需求→架构→数据→算法→前后端→评估→部署→交付）。

## Product Overview

- 形成一套可直接用于论文与答辩的系统文档集，并给出从原型到完整系统的实现流程蓝图。

## Core Features

- 多源数据接入、知识图谱构建、智能推荐与分析、可视化交互、效果评估与反馈的全链路描述。
- 控制台包含缺陷概览、图谱可视化、推荐结果与评估图表的展示效果，界面风格专业简洁。

## Tech Stack Selection

- 后端：Python 3.9+、FastAPI、Celery、Redis
- 图数据库：Neo4j 4.x
- 关系数据库：PostgreSQL 或 SQLite
- 检索：Elasticsearch（可选）
- NLP/相似度：spaCy / transformers / TF-IDF
- 代码解析：tree-sitter / Python ast
- 前端：Vue 3 + TDesign + ECharts/D3.js
- 部署：Docker + Docker Compose

## Implementation Approach

- 以模块化分层架构组织后端（接入→抽取→图谱→推荐→评估），前端以管理控制台为核心交互入口。
- 推荐机制采用“文本相似度+图谱结构传播+历史修复特征”的融合策略，统一评分后输出Top-K。
- 采用异步任务处理耗时构建流程，降低主线程阻塞；检索与推荐缓存热门查询以优化响应。

## Implementation Notes

- 图谱构建与推荐计算为性能热点，优先以增量构建、批处理、异步队列与缓存降低时延。
- API输出保持稳定版本化；图谱与搜索索引更新需提供回滚与重建策略。
- 兼容普通PC部署，避免重资源依赖，支持可选组件（如ES）。

## Architecture Design

- 分层结构：数据接入层 → 知识构建层 → 智能服务层 → 交互展示层，评估与反馈贯穿各层。
- 关键服务：接入器/抽取器/标准化器、图谱构建器、推荐与分析服务、评估统计服务、API网关。

## Directory Structure

```
CAIDR/
├── backend/                         # [NEW] 后端服务根目录
│   ├── app/
│   │   ├── api/                      # [NEW] RESTful 路由，含缺陷/图谱/推荐/评估/反馈
│   │   ├── core/                     # [NEW] 配置、常量、日志与安全
│   │   ├── models/                   # [NEW] ORM模型与图谱数据模型
│   │   ├── schemas/                  # [NEW] 请求/响应 Pydantic 模型
│   │   ├── services/                 # [NEW] 业务逻辑：接入、抽取、图谱、推荐、评估
│   │   └── main.py                   # [NEW] FastAPI 入口
│   ├── tests/                        # [NEW] 单元与集成测试
│   └── requirements.txt              # [NEW] 依赖清单
├── frontend/                         # [NEW] 管理控制台
│   ├── src/                          # [NEW] 页面、组件与状态管理
│   └── package.json                  # [NEW] 前端依赖
├── scripts/                          # [NEW] 初始化、导入、批处理脚本
├── docs/                             # [NEW] 中英文文档输出目录
│   ├── zh/                            # [NEW] 中文文档集合
│   └── en/                            # [NEW] 英文文档集合
├── data/                             # [NEW] 示例数据与导入文件
└── docker-compose.yml                # [NEW] 一键部署编排
```

## Design Style

- 风格定位：商务专业、精致克制、信息密度合理，强调图谱与指标可视化。
- 交互特征：细微动效、卡片层级、悬浮提示与统一Toast反馈；表格与图表联动。

## Page Planning

1. **系统总览（Dashboard）**

- 顶部导航：品牌/全局搜索/用户入口；底部导航：快捷入口与版权。
- 指标卡片区：处理效率、Top-K准确率、匹配成功率。
- 缺陷趋势图：折线/柱状对比，支持时间筛选。
- 待处理列表：按优先级分组，支持快速跳转详情。

2. **缺陷详情页**

- 顶部导航与底部导航同上。
- 缺陷摘要区：标题、级别、状态、复现步骤。
- 推荐面板：相关代码Top-K、历史解决方案。
- 影响范围视图：依赖路径与模块清单。
- 反馈区：有用/无用与备注输入。

3. **知识图谱页**

- 顶部导航与底部导航同上。
- 图谱主视图：文本图谱/代码图谱切换与图例。
- 筛选面板：实体类型、关系类型、深度控制。
- 详情抽屉：节点属性、关联缺陷与文档。
- 路径高亮：展示实体到代码的关联路径。

4. **评估与反馈页**

- 顶部导航与底部导航同上。
- 指标概览卡：准确率、定位命中率、平均修复时长。
- 推荐效果柱状图：Top1/Top3/Top5对比。
- 反馈分布饼图：有用/无用占比。
- 迭代建议区：基于反馈生成调整摘要。

5. **系统配置与集成页**

- 顶部导航与底部导航同上。
- 数据源配置卡：GitHub/GitLab/Jira连接信息。
- 任务队列状态：构建任务/抽取任务进度。
- API密钥管理：鉴权与访问控制。
- 导出与备份：Excel/Markdown导出入口。

## Agent Extensions

### SubAgent

- **code-explorer**
- Purpose: 扫描工作区并确认现有目录与可复用结构
- Expected outcome: 输出可用目录与文件状态，避免路径假设