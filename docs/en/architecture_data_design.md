# Architecture and Data Design (English)

## Table of Contents
- [1. Layered Architecture](#1-layered-architecture)
- [2. Core Services and Responsibilities](#2-core-services-and-responsibilities)
- [3. Relational Data Model](#3-relational-data-model)
- [4. Graph Model (Neo4j)](#4-graph-model-neo4j)
- [5. Search Index Design (Optional)](#5-search-index-design-optional)
- [6. API Inventory](#6-api-inventory)
- [7. Performance and Reliability](#7-performance-and-reliability)
- [8. Security and Compliance](#8-security-and-compliance)

---

## 1. Layered Architecture
The system adopts five layers:
- **Data Ingestion**: defect platforms, code repositories, documents
- **Knowledge Construction**: entity/relationship extraction, text+code graphs
- **Intelligent Services**: recommendation and analysis
- **Presentation**: web console and graph visualization
- **Evaluation & Feedback**: metrics and iteration loop

```mermaid
flowchart TB
  A[Data Ingestion] --> B[Knowledge Construction]
  B --> C[Intelligent Services]
  C --> D[Presentation]
  D --> E[Evaluation & Feedback]
  E --> B
```

---

## 2. Core Services and Responsibilities
- **Ingestion Service**: GitHub/GitLab/Jira, Git/SVN
- **Extraction Service**: issue fields, doc entities, code AST
- **Graph Service**: text/code KG, alignment
- **Recommendation Service**: code recommendation, solution recommendation
- **Evaluation Service**: metrics and dashboards
- **Export Service**: Markdown/Excel export

---

## 3. Relational Data Model
**Defect**: `id`, `title`, `description`, `severity`, `priority`, `status`, `created_at`, `closed_at`

**Code Entity**: `id`, `type`, `name`, `path`, `signature`, `last_modified_at`

**Document Entity**: `id`, `type`, `name`, `source`, `summary`

**Feedback**: `id`, `defect_id`, `target_id`, `useful`, `comment`

---

## 4. Graph Model (Neo4j)
**Node Types**: `Defect`, `CodeEntity`, `DocEntity`, `Commit`

**Relation Types**: `MENTIONS`, `CALLS`, `IMPACTS`, `ALIGNS_WITH`, `FIXED_BY`

**Properties**: e.g., `CodeEntity{name, type, path, complexity}`

---

## 5. Search Index Design (Optional)
**Elasticsearch index**: `defect_index` with `title`, `description`, `labels`, `module`

---

## 6. API Inventory
**External REST APIs**
- `GET /api/v1/defects`
- `GET /api/v1/defects/{id}`
- `GET /api/v1/defects/{id}/recommendations`
- `POST /api/v1/feedback`
- `GET /api/v1/graph/query`

**Internal Interfaces**
- Extractor → Graph: `build_graph(payload)`
- Recommender → Evaluation: `submit_metrics(metrics)`

---

## 7. Performance and Reliability
- Async tasks with Celery
- Cache hot queries with Redis
- Incremental graph updates and rollback

---

## 8. Security and Compliance
- API Key/JWT authentication
- Role-based access control
- Open-source license and privacy compliance

---

**Reference Style**: GB/T 7714
