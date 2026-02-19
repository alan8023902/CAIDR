from app.core.config import settings
from app.integrations.http_client import HttpClient

try:  # optional dependency
    from github import Github
except Exception:  # pragma: no cover
    Github = None


class GitHubIssuesClient:
    def __init__(self):
        headers = {}
        if settings.github_token:
            headers["Authorization"] = f"token {settings.github_token}"
        self.client = HttpClient(headers=headers)
        self._gh = Github(settings.github_token) if Github and settings.github_token else None


    def fetch_issues(
        self,
        owner: str,
        repo: str,
        state: str = "all",
        max_pages: int = 5,
        include_comments: bool = False,
        comment_limit: int = 5,
    ) -> list[dict]:
        if self._gh:
            repository = self._gh.get_repo(f"{owner}/{repo}")
            issues = repository.get_issues(state=state)
            items = []
            for idx, issue in enumerate(issues):
                if idx >= max_pages * 100:
                    break
                if getattr(issue, "pull_request", None):
                    continue
                comments = []
                if include_comments:
                    try:
                        for cidx, comment in enumerate(issue.get_comments()):
                            if cidx >= comment_limit:
                                break
                            comments.append(
                                {
                                    "author": getattr(comment.user, "login", None),
                                    "content": comment.body or "",
                                    "created_at": getattr(comment, "created_at", None),
                                }
                            )
                    except Exception:
                        comments = []
                items.append(
                    {
                        "number": issue.number,
                        "title": issue.title or "",
                        "body": issue.body or "",
                        "state": issue.state,
                        "user": {"login": getattr(issue.user, "login", None)} if issue.user else None,
                        "assignee": {"login": getattr(issue.assignee, "login", None)} if issue.assignee else None,
                        "created_at": getattr(issue, "created_at", None),
                        "closed_at": getattr(issue, "closed_at", None),
                        "comments": comments,
                    }
                )
            return items
        url = f"{settings.github_api}/repos/{owner}/{repo}/issues"
        items = self.client.paged_get(url, params={"state": state, "per_page": 100}, max_pages=max_pages)
        if include_comments:
            for item in items:
                comments_url = item.get("comments_url")
                if not comments_url:
                    item["comments"] = []
                    continue
                try:
                    comments = self.client.get_json(comments_url, params={"per_page": comment_limit})
                    item["comments"] = [
                        {
                            "author": (c.get("user") or {}).get("login"),
                            "content": c.get("body") or "",
                            "created_at": c.get("created_at"),
                        }
                        for c in comments[:comment_limit]
                    ]
                except Exception:
                    item["comments"] = []
        return items

