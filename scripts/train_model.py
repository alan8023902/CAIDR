import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from app.core.config import settings
from app.repositories.issue_repo import IssueRepository
from app.repositories.code_repo import CodeRepository
from app.training.dataset import build_dataset
from app.training.model import train_model





def main():
    issues = IssueRepository().list_all()
    code_entities = CodeRepository().list_all()
    X, y, _ = build_dataset(issues, code_entities, label_mode="heuristic")
    path = train_model(X, y, settings.model_path)
    print({"model_path": path, "samples": len(X), "positives": sum(y)})


if __name__ == "__main__":
    main()
