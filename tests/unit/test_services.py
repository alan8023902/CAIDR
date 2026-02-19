from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.repositories.storage import reset_store
from app.services.ingest_service import IssueIngestService, RepoIngestService, DocIngestService
from app.services.graph_service import GraphService
from app.services.recommend_service import CodeRecommendService
from app.services.impact_service import ImpactService
from app.services.metrics_service import MetricsService



def test_services_pipeline():
    reset_store()
    issue_service = IssueIngestService()
    repo_service = RepoIngestService()
    doc_service = DocIngestService()

    issue_service.persist(issue_service.fetch_issues("sample"))
    repo_service.persist(repo_service.read_entities("sample"))
    doc_service.persist(doc_service.collect_docs("sample"))

    nodes, edges = GraphService().build()
    assert nodes > 0
    assert edges >= 0

    recs = CodeRecommendService().recommend("DEF-1", 3)
    assert len(recs) <= 3

    impact = ImpactService().analyze("CODE-2", 2)
    assert impact["depth"] == 2

    metrics = MetricsService().compute_summary()
    assert "topk_hit_rate" in metrics
