# 架构与数据设计（中文）

## 目录
- [1. 分层架构说明](#1-分层架构说明)
- [2. 关键服务与职责](#2-关键服务与职责)
- [3. 数据模型设计（关系型）](#3-数据模型设计关系型)
- [4. 图谱模型设计（Neo4j）](#4-图谱模型设计neo4j)
- [5. 搜索索引设计（可选）](#5-搜索索引设计可选)
- [6. 接口清单（模块间与对外）](#6-接口清单模块间与对外)
- [7. 性能与可靠性设计](#7-性能与可靠性设计)
- [8. 安全与合规](#8-安全与合规)

---

## 1. 分层架构说明
系统采用五层架构：
- **数据接入层**：对接缺陷平台、代码仓库、项目文档
- **知识构建层**：抽取实体/关系，构建文本与代码图谱
- **智能服务层**：推荐与分析、优先级建议、修复思路生成
- **交互展示层**：控制台、图谱可视化、评估面板
- **评估反馈层**：指标统计与反馈闭环

```mermaid
flowchart TB
  A[数据接入层] --> B[知识构建层]
  B --> C[智能服务层]
  C --> D[交互展示层]
  D --> E[评估反馈层]
  E --> B
```

---

## 2. 关键服务与职责
- **接入服务**：对接 GitHub/GitLab/Jira 与 Git/SVN
- **抽取服务**：缺陷字段抽取、文档实体抽取、代码AST解析
- **图谱服务**：构建文本/代码图谱，执行双源对齐
- **推荐服务**：相关代码推荐、历史方案推荐、影响范围分析
- **评估服务**：计算准确率与效率指标，维护指标报表
- **导出服务**：支持 Markdown/Excel 导出

---

## 3. 数据模型设计（关系型）
**缺陷表（defect）**
- `id`、`title`、`description`、`severity`、`priority`、`status`
- `reporter`、`assignee`、`created_at`、`closed_at`

**代码实体表（code_entity）**
- `id`、`type`（file/class/function）
- `name`、`path`、`signature`、`last_modified_at`

**文档实体表（doc_entity）**
- `id`、`type`（module/api/feature）
- `name`、`source`、`summary`

**反馈表（feedback）**
- `id`、`defect_id`、`target_id`、`useful`、`comment`

---

## 4. 图谱模型设计（Neo4j）
**节点类型**
- `Defect`、`CodeEntity`、`DocEntity`、`Commit`

**关系类型**
- `MENTIONS`（缺陷-实体）
- `CALLS`（函数调用）
- `IMPACTS`（影响链路）
- `ALIGNS_WITH`（文本-代码对齐）
- `FIXED_BY`（缺陷-修复提交）

**属性示例**
- `CodeEntity{name, type, path, complexity}`
- `Defect{severity, priority, status}`

---

## 5. 搜索索引设计（可选）
**Elasticsearch Index：defect_index**
- `title`、`description`、`labels`、`module`
- 分词：中文分词（如ik），支持模糊检索与向量检索

---

## 6. 接口清单（模块间与对外）
**对外 REST API（示例）**
- `GET /api/v1/defects`：缺陷列表
- `GET /api/v1/defects/{id}`：缺陷详情
- `GET /api/v1/defects/{id}/recommendations`：推荐结果
- `POST /api/v1/feedback`：提交反馈
- `GET /api/v1/graph/query`：图谱查询

**模块间接口**
- 抽取服务 → 图谱服务：`build_graph(payload)`
- 推荐服务 → 评估服务：`submit_metrics(metrics)`

---

## 7. 性能与可靠性设计
- 异步任务（Celery）处理图谱构建与大规模抽取
- 关键查询缓存（Redis）降低响应延迟
- 图谱增量更新与回滚机制

---

## 8. 安全与合规
- API 鉴权（API Key/JWT）
- 数据访问控制（角色权限）
- 遵循开源协议与数据隐私合规

---

**引用格式**：GB/T 7714
