from app.repositories.issue_repo import IssueRepository


class PriorityService:
    def __init__(self):
        self.issue_repo = IssueRepository()

    def score(self, defect_id: str) -> dict:
        issue = self.issue_repo.get(defect_id)
        if not issue:
            return {"defect_id": defect_id, "priority": "unknown", "score": 0.0}
        base = {"low": 0.2, "medium": 0.5, "high": 0.8, "critical": 1.0}.get(
            issue.get("priority", "medium"), 0.5
        )
        return {"defect_id": defect_id, "priority": issue.get("priority"), "score": base}
