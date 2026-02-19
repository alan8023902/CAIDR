# Test Plan & Report Template (English)

## Table of Contents
- [1. Test Objectives](#1-test-objectives)
- [2. Scope](#2-scope)
- [3. Environment](#3-environment)
- [4. Test Types](#4-test-types)
- [5. Test Cases](#5-test-cases)
- [6. Defect Process](#6-defect-process)
- [7. Report Template](#7-report-template)

---

## 1. Test Objectives
Validate functions, interfaces, and performance for the five modules.

## 2. Scope
Covers functional and non-functional requirements across ingestion, KG, recommendation, UI, and evaluation.

## 3. Environment
Standard PC, Python 3.8+, Neo4j.

## 4. Test Types
Unit, integration, system, performance, acceptance.

## 5. Test Cases
| Module | Case | Input | Expected |
|---|---|---|---|
| Ingestion | GitHub fetch | Repo | Issues |
| KG | Text KG build | Docs | Nodes/relations |
| Rec | Code rec | Defect | Top-K |

## 6. Defect Process
Log → Triage → Fix → Regression → Close.

## 7. Report Template
Include charts for accuracy, match rate, efficiency, feedback.

```mermaid
pie
  title User Feedback
  "Positive" : 70
  "Neutral" : 20
  "Negative" : 10
```

References: GB/T 7714.
