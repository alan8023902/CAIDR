import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from app.repositories.issue_repo import IssueRepository
from app.repositories.code_repo import CodeRepository
from app.training.dataset import build_dataset





def main():
    issues = IssueRepository().list_all()
    code_entities = CodeRepository().list_all()
    X, y, pairs = build_dataset(issues, code_entities, label_mode="heuristic")
    print({"samples": len(X), "positives": sum(y)})
    for idx in range(min(5, len(pairs))):
        print(pairs[idx], y[idx])


if __name__ == "__main__":
    main()
