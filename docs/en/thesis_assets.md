# Thesis Assets (English)

## Table of Contents
- [1. Framework Idea](#1-framework-idea)
- [2. Module Summary](#2-module-summary)
- [3. Dual Knowledge Graph Method](#3-dual-knowledge-graph-method)
- [4. Recommendation Design](#4-recommendation-design)
- [5. Graph Snapshot Placeholders](#5-graph-snapshot-placeholders)
- [6. Experimental Data & Charts](#6-experimental-data--charts)
- [7. Reusable Paragraphs](#7-reusable-paragraphs)

---

## 1. Framework Idea
Integrate multi-source data to build text+code knowledge graphs and deliver context-aware defect repair recommendations.

## 2. Module Summary
Ingestion, KG construction, recommendation, presentation, evaluation.

## 3. Dual Knowledge Graph Method
Text KG from documents; code KG from structure and calls; alignment via entity matching and similarity.

## 4. Recommendation Design
Fusion scoring of text similarity, graph propagation, and historical fixes.

## 5. Graph Snapshot Placeholders
- Text KG snapshot
- Code KG snapshot
- Fusion graph

## 6. Experimental Data & Charts
- Top-K hit rate bar chart (`docs/figures/topk_bars.png`)
- Issue trend line chart (`docs/figures/issue_trend.png`)
- Module distribution bar chart (`docs/figures/module_dist.png`)
- Feedback distribution chart (`docs/figures/feedback_dist.png`)
- Exports: `data/exports/metrics_summary.json`, `data/exports/metrics_summary.xlsx`, `data/exports/*.csv`
- Generate by running `python scripts/export_experiment_assets.py` or `python scripts/run_full_test.py`


## 7. Reusable Paragraphs
Introduction, system design, experiments, conclusion.
