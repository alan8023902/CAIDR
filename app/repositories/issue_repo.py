from app.repositories.storage import STORE, save_cache


class IssueRepository:
    def save_many(self, issues: list[dict]) -> int:
        for item in issues:
            STORE["issues"][item["id"]] = item
        save_cache()
        return len(issues)

    def list_all(self) -> list[dict]:
        return list(STORE["issues"].values())

    def get(self, issue_id: str) -> dict | None:
        return STORE["issues"].get(issue_id)

