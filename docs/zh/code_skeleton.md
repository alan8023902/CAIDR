# 代码实现骨架（任务级细化）

## 目录
- [1. 项目结构与模块分层](#1-项目结构与模块分层)
- [2. 任务清单与代码骨架](#2-任务清单与代码骨架)
- [3. 关键数据结构与模型](#3-关键数据结构与模型)
- [4. 任务间调用关系](#4-任务间调用关系)

---

## 1. 项目结构与模块分层
```text
caidr/
  app/
    api/
      routes/
        ingest.py
        graph.py
        recommend.py
        analyze.py
        metrics.py
    core/
      config.py
      logging.py
      errors.py
    domain/
      models.py
      schemas.py
    services/
      ingest_service.py
      extract_service.py
      normalize_service.py
      graph_service.py
      align_service.py
      recommend_service.py
      impact_service.py
      priority_service.py
      idea_service.py
      metrics_service.py
      feedback_service.py
    repositories/
      issue_repo.py
      code_repo.py
      doc_repo.py
      graph_repo.py
    tasks/
      pipeline.py
      scheduler.py
    ui/
      dashboard/
      defect_detail/
      graph_view/
      evaluation/
  scripts/
    import_sample_data.py
    build_graph.py
  tests/
    unit/
    integration/
```

---

## 2. 任务清单与代码骨架

### 2.1 多源接入与抽取
**任务 2.1.1：缺陷系统接入**
```python
# app/services/ingest_service.py
class IssueIngestService:
    def fetch_issues(self, source: str, query: dict) -> list:
        """从GitHub/GitLab/Jira拉取缺陷数据"""
        raise NotImplementedError

    def persist(self, issues: list) -> int:
        """落库存储"""
        raise NotImplementedError
```

**任务 2.1.2：代码仓库接入**
```python
# app/services/ingest_service.py
class RepoIngestService:
    def clone_or_pull(self, repo_url: str, branch: str) -> str:
        raise NotImplementedError

    def read_commits(self, repo_path: str) -> list:
        raise NotImplementedError
```

**任务 2.1.3：文档采集**
```python
# app/services/ingest_service.py
class DocIngestService:
    def collect_docs(self, paths: list) -> list:
        raise NotImplementedError
```

### 2.2 结构化抽取与标准化
**任务 2.2.1：缺陷字段抽取**
```python
# app/services/extract_service.py
class IssueExtractService:
    def parse_fields(self, raw_issue: dict) -> dict:
        raise NotImplementedError
```

**任务 2.2.2：代码结构解析**
```python
# app/services/extract_service.py
class CodeExtractService:
    def parse_ast(self, repo_path: str) -> list:
        raise NotImplementedError

    def build_call_graph(self, ast_nodes: list) -> list:
        raise NotImplementedError
```

**任务 2.2.3：文档实体抽取**
```python
# app/services/extract_service.py
class DocExtractService:
    def extract_entities(self, doc_text: str) -> list:
        raise NotImplementedError
```

**任务 2.2.4：数据标准化**
```python
# app/services/normalize_service.py
class NormalizeService:
    def normalize_issue(self, issue: dict) -> dict:
        raise NotImplementedError

    def normalize_code_entity(self, entity: dict) -> dict:
        raise NotImplementedError
```

### 2.3 双源知识图谱构建
**任务 2.3.1：文本图谱构建**
```python
# app/services/graph_service.py
class TextGraphService:
    def build_text_graph(self, entities: list, relations: list) -> None:
        raise NotImplementedError
```

**任务 2.3.2：代码图谱构建**
```python
# app/services/graph_service.py
class CodeGraphService:
    def build_code_graph(self, nodes: list, edges: list) -> None:
        raise NotImplementedError
```

**任务 2.3.3：双源对齐融合**
```python
# app/services/align_service.py
class AlignService:
    def align_entities(self, text_entities: list, code_entities: list) -> list:
        raise NotImplementedError

    def fuse_graphs(self, alignments: list) -> None:
        raise NotImplementedError
```

### 2.4 智能推荐与分析
**任务 2.4.1：相关代码推荐**
```python
# app/services/recommend_service.py
class CodeRecommendService:
    def recommend(self, defect_id: str, top_k: int) -> list:
        raise NotImplementedError
```

**任务 2.4.2：历史方案推荐**
```python
# app/services/recommend_service.py
class SolutionRecommendService:
    def recommend(self, defect_id: str, top_k: int) -> list:
        raise NotImplementedError
```

**任务 2.4.3：影响范围分析**
```python
# app/services/impact_service.py
class ImpactService:
    def analyze(self, code_entity_id: str, depth: int) -> dict:
        raise NotImplementedError
```

**任务 2.4.4：优先级建议**
```python
# app/services/priority_service.py
class PriorityService:
    def score(self, defect_id: str) -> dict:
        raise NotImplementedError
```

**任务 2.4.5：修复思路生成**
```python
# app/services/idea_service.py
class RepairIdeaService:
    def generate(self, defect_id: str) -> dict:
        raise NotImplementedError
```

### 2.5 评估与反馈闭环
**任务 2.5.1：评估指标统计**
```python
# app/services/metrics_service.py
class MetricsService:
    def compute_topk(self, records: list, k: int) -> dict:
        raise NotImplementedError
```

**任务 2.5.2：反馈标注更新**
```python
# app/services/feedback_service.py
class FeedbackService:
    def submit(self, defect_id: str, label: dict) -> None:
        raise NotImplementedError
```

### 2.6 API路由与任务编排
**任务 2.6.1：REST API路由**
```python
# app/api/routes/ingest.py
def ingest_issues():
    raise NotImplementedError

# app/api/routes/recommend.py
def recommend_code():
    raise NotImplementedError
```

**任务 2.6.2：任务流水线**
```python
# app/tasks/pipeline.py
def build_pipeline(defect_batch: list) -> dict:
    raise NotImplementedError
```

---

## 3. 关键数据结构与模型
```python
# app/domain/models.py
class Defect:
    id: str
    title: str
    description: str
    priority: str

class CodeEntity:
    id: str
    file_path: str
    name: str

class DocEntity:
    id: str
    title: str
    content: str
```

---

## 4. 任务间调用关系
```text
Ingest -> Extract -> Normalize -> GraphBuild -> Align -> Recommend/Analyze -> Metrics -> Feedback
```

---

**说明**：以上骨架用于论文附录与开发指导，具体实现可按技术栈选择（FastAPI + Neo4j + Vue）。
