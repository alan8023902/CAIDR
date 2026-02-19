# Technical Design Document (with Recommendation Algorithm)

## Table of Contents
- [1. Introduction](#1-introduction)
- [2. Architecture](#2-architecture)
- [3. Module Design](#3-module-design)
- [4. Recommendation & Analysis Design](#4-recommendation--analysis-design)
- [5. Database Design](#5-database-design)
- [6. API Design](#6-api-design)
- [7. Deployment & Ops](#7-deployment--ops)
- [8. Appendix](#8-appendix)

---

## 1. Introduction
Goals: modular, scalable, high-performance prototype.

## 2. Architecture
```mermaid
flowchart TB
  A[Data Sources] --> B[Ingestion & Extraction]
  B --> C[KG Construction]
  C --> D[Intelligent Services]
  D --> E[Presentation]
  F[Evaluation] -.-> B
  F -.-> C
  F -.-> D
  F -.-> E
```

---

## 3. Module Design
Ingestion, extraction, KG construction, recommendation, UI, evaluation.

---

## 4. Recommendation & Analysis Design
**Fusion formula**:
\[Score = \alpha S_{text} + \beta S_{graph} + \gamma S_{history}\]

**Pseudocode**:
```text
entities = extract_entities(defect_text)
seed_nodes = map_to_graph(entities)
score_graph = personalized_pagerank(seed_nodes)
score_text = text_similarity(defect_text, code_comments)
score_history = history_weight(code_changes)
final_score = fuse(score_text, score_graph, score_history)
return TopK(final_score)
```

---

## 5. Database Design
Relational + graph + optional search index.

---

## 6. API Design
Module-to-module RESTful calls and external endpoints.

---

## 7. Deployment & Ops
Docker Compose, logging, monitoring.

---

## 8. Appendix
```mermaid
classDiagram
  class Defect
  class CodeEntity
  class DocEntity
  Defect --> CodeEntity
  Defect --> DocEntity
```

References: GB/T 7714 style.
