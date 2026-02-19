from app.core.config import settings
from app.integrations.http_client import HttpClient


class GiteeIssuesClient:
    def __init__(self):
        headers = {}
        self.client = HttpClient(headers=headers)

    def fetch_issues(
        self,
        owner: str,
        repo: str,
        state: str = "all",
        max_pages: int = 5,
        include_comments: bool = False,
        comment_limit: int = 5,
    ) -> list[dict]:
        url = f"{settings.gitee_api}/repos/{owner}/{repo}/issues"
        params = {"state": state, "per_page": 100}
        if settings.gitee_token:
            params["access_token"] = settings.gitee_token
        items = self.client.paged_get(url, params=params, max_pages=max_pages)
        if include_comments:
            for item in items:
                number = item.get("number")
                if not number:
                    item["comments"] = []
                    continue
                comments_url = f"{settings.gitee_api}/repos/{owner}/{repo}/issues/{number}/comments"
                params = {"per_page": comment_limit}
                if settings.gitee_token:
                    params["access_token"] = settings.gitee_token
                try:
                    comments = self.client.get_json(comments_url, params=params)
                    item["comments"] = [
                        {
                            "author": (c.get("user") or {}).get("name") or (c.get("user") or {}).get("login"),
                            "content": c.get("body") or "",
                            "created_at": c.get("created_at"),
                        }
                        for c in comments[:comment_limit]
                    ]
                except Exception:
                    item["comments"] = []
        return items

