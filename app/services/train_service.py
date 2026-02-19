from app.core.config import settings
from app.repositories.issue_repo import IssueRepository
from app.repositories.code_repo import CodeRepository
from app.training.dataset import build_dataset
from app.training.model import train_model


class TrainService:
    def train(self) -> dict:
        issues = IssueRepository().list_all()
        code_entities = CodeRepository().list_all()
        X, y, _ = build_dataset(issues, code_entities, label_mode="heuristic")
        model_path = train_model(X, y, settings.model_path)
        return {"model_path": model_path, "samples": len(X), "positives": sum(y)}
