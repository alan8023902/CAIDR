import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from app.tasks.pipeline import build_pipeline
from app.services.recommend_service import CodeRecommendService, SolutionRecommendService
from app.services.impact_service import ImpactService
from app.services.metrics_service import MetricsService
from app.training.dataset import build_dataset
from app.training.model import train_model
from app.core.config import settings
from app.repositories.issue_repo import IssueRepository
from app.repositories.code_repo import CodeRepository
from scripts.export_experiment_assets import export_assets






def main():
    summary = build_pipeline()
    print("pipeline", summary)

    issues = IssueRepository().list_all()
    code_entities = CodeRepository().list_all()
    X, y, _ = build_dataset(issues, code_entities, label_mode="heuristic")
    if X:
        train_model(X, y, settings.model_path)
        print("train", {"samples": len(X), "positives": sum(y)})

    print("code_recommend", CodeRecommendService().recommend("DEF-1", 3))
    print("solution_recommend", SolutionRecommendService().recommend("DEF-2", 3))
    print("impact", ImpactService().analyze("CODE-2", 2))
    print("metrics", MetricsService().compute_summary())
    export_result = export_assets()
    print("export", {"export_dir": export_result["export_dir"], "figure_dir": export_result["figure_dir"]})



if __name__ == "__main__":
    main()

