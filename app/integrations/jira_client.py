from app.core.config import settings
from app.integrations.http_client import HttpClient


class JiraIssuesClient:
    def __init__(self):
        headers = {"Accept": "application/json"}
        self.client = HttpClient(headers=headers)

    def fetch_issues(
        self,
        jql: str,
        max_pages: int = 5,
        include_comments: bool = False,
        comment_limit: int = 5,
    ) -> list[dict]:
        if not settings.jira_base_url:
            return []
        url = f"{settings.jira_base_url}/rest/api/3/search"
        auth = (settings.jira_user, settings.jira_token) if settings.jira_user and settings.jira_token else None
        items = []
        start_at = 0
        for _ in range(max_pages):
            params = {"jql": jql, "startAt": start_at, "maxResults": 50}
            response = self.client.get_json(url, params=params) if not auth else None
            if auth:
                import requests

                r = requests.get(url, params=params, auth=auth, headers=self.client.headers, timeout=20)
                r.raise_for_status()
                response = r.json()
            batch = response.get("issues", [])
            if not batch:
                break
            if include_comments:
                for issue in batch:
                    fields = issue.get("fields", {})
                    comments = (fields.get("comment") or {}).get("comments") or []
                    issue["comments"] = comments[:comment_limit]
            items.extend(batch)
            start_at += len(batch)
        return items

