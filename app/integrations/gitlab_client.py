from urllib.parse import quote_plus
from app.core.config import settings
from app.integrations.http_client import HttpClient

try:  # optional dependency
    import gitlab as gitlab_sdk
except Exception:  # pragma: no cover
    gitlab_sdk = None


class GitLabIssuesClient:
    def __init__(self):
        headers = {}
        if settings.gitlab_token:
            headers["PRIVATE-TOKEN"] = settings.gitlab_token
        self.client = HttpClient(headers=headers)
        self._gl = None
        if gitlab_sdk:
            self._gl = gitlab_sdk.Gitlab(settings.gitlab_api, private_token=settings.gitlab_token)

    def fetch_issues(
        self,
        project: str,
        state: str = "all",
        max_pages: int = 5,
        include_comments: bool = False,
        comment_limit: int = 5,
    ) -> list[dict]:
        if self._gl:
            try:
                proj = self._gl.projects.get(project)
                issues = proj.issues.list(all=True, state=state)
            except Exception:
                return []
            items = []
            for idx, issue in enumerate(issues):
                if idx >= max_pages * 100:
                    break
                comments = []
                if include_comments:
                    try:
                        notes = issue.notes.list(all=True)
                        for cidx, note in enumerate(notes):
                            if cidx >= comment_limit:
                                break
                            comments.append(
                                {
                                    "author": getattr(note.author, "name", None),
                                    "content": note.body or "",
                                    "created_at": getattr(note, "created_at", None),
                                }
                            )
                    except Exception:
                        comments = []
                items.append(
                    {
                        "iid": issue.iid,
                        "title": issue.title or "",
                        "description": issue.description or "",
                        "state": issue.state,
                        "author": {"name": getattr(issue.author, "name", None)} if issue.author else None,
                        "assignee": {"name": getattr(issue.assignee, "name", None)} if issue.assignee else None,
                        "created_at": getattr(issue, "created_at", None),
                        "closed_at": getattr(issue, "closed_at", None),
                        "comments": comments,
                    }
                )
            return items
        project_id = quote_plus(project)
        url = f"{settings.gitlab_api}/projects/{project_id}/issues"
        items = self.client.paged_get(url, params={"state": state, "per_page": 100}, max_pages=max_pages)
        if include_comments:
            for item in items:
                issue_iid = item.get("iid")
                if not issue_iid:
                    item["comments"] = []
                    continue
                comments_url = f"{settings.gitlab_api}/projects/{project_id}/issues/{issue_iid}/notes"
                try:
                    notes = self.client.get_json(comments_url, params={"per_page": comment_limit})
                    item["comments"] = [
                        {
                            "author": (c.get("author") or {}).get("name"),
                            "content": c.get("body") or "",
                            "created_at": c.get("created_at"),
                        }
                        for c in notes[:comment_limit]
                    ]
                except Exception:
                    item["comments"] = []
        return items


