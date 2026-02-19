import json
from pathlib import Path
from app.repositories.issue_repo import IssueRepository
from app.repositories.code_repo import CodeRepository
from app.repositories.doc_repo import DocRepository
from app.integrations.github_client import GitHubIssuesClient
from app.integrations.gitlab_client import GitLabIssuesClient
from app.integrations.gitee_client import GiteeIssuesClient
from app.integrations.jira_client import JiraIssuesClient
from app.integrations.db_client import DatabaseIssuesClient
from app.integrations.repo_cloner import RepoCloner
from app.integrations.repo_scanner import scan_repo
from app.integrations.doc_scanner import scan_docs


class IssueIngestService:
    def __init__(self):
        self.repo = IssueRepository()

    def fetch_issues(self, source: str, query: dict | None = None) -> list[dict]:
        query = query or {}
        include_comments = query.get("include_comments", True)

        comment_limit = query.get("comment_limit", 5)
        if source == "sample":
            data_path = Path("data/sample_issues.json")
            return json.loads(data_path.read_text(encoding="utf-8"))
        if source == "github":
            items = GitHubIssuesClient().fetch_issues(
                query["owner"],
                query["repo"],
                query.get("state", "all"),
                include_comments=include_comments,
                comment_limit=comment_limit,
            )
            return [self._normalize_github(item) for item in items]
        if source == "gitlab":
            items = GitLabIssuesClient().fetch_issues(
                query["project"],
                query.get("state", "all"),
                include_comments=include_comments,
                comment_limit=comment_limit,
            )
            return [self._normalize_gitlab(item) for item in items]
        if source == "gitee":
            items = GiteeIssuesClient().fetch_issues(
                query["owner"],
                query["repo"],
                query.get("state", "all"),
                include_comments=include_comments,
                comment_limit=comment_limit,
            )
            return [self._normalize_gitee(item) for item in items]
        if source == "jira":
            items = JiraIssuesClient().fetch_issues(
                query.get("jql", ""),
                include_comments=include_comments,
                comment_limit=comment_limit,
            )
            return [self._normalize_jira(item) for item in items]
        if source == "db":
            items = DatabaseIssuesClient().fetch_issues()
            return [self._normalize_generic(item) for item in items]
        if source == "file":
            data_path = Path(query["path"])
            return json.loads(data_path.read_text(encoding="utf-8"))
        return []


    def persist(self, issues: list[dict]) -> int:
        return self.repo.save_many(issues)

    def _normalize_labels(self, labels: list) -> list[str]:
        normalized = []
        for label in labels:
            if isinstance(label, str):
                normalized.append(label.lower())
            elif isinstance(label, dict):
                name = label.get("name") or label.get("title")
                if name:
                    normalized.append(str(name).lower())
        return normalized

    def _extract_priority(self, labels: list[str], fallback: str | None = None) -> str:
        candidates = [label.lower() for label in (labels or [])]
        if any(key in candidates for key in ["p0", "p1", "critical", "urgent", "high", "blocker"]):
            return "high"
        if any(key in candidates for key in ["p2", "medium", "normal"]):
            return "medium"
        if any(key in candidates for key in ["p3", "low", "minor", "trivial"]):
            return "low"
        if fallback:
            return str(fallback).lower()
        return "medium"

    def _extract_severity(self, labels: list[str]) -> str | None:
        candidates = [label.lower() for label in (labels or [])]
        if any(key in candidates for key in ["sev1", "s1", "critical", "blocker"]):
            return "critical"
        if any(key in candidates for key in ["sev2", "s2", "major", "high"]):
            return "major"
        if any(key in candidates for key in ["sev3", "s3", "minor", "low"]):
            return "minor"
        return None


    def _normalize_generic(self, item: dict) -> dict:
        labels = self._normalize_labels(item.get("labels") or [])
        return {
            "id": str(item.get("id") or item.get("key") or item.get("issue_id")),
            "title": item.get("title") or item.get("summary") or "",
            "description": item.get("description") or item.get("body") or "",
            "priority": self._extract_priority(labels, item.get("priority")),
            "severity": self._extract_severity(labels) or (item.get("severity") or "medium").lower(),
            "status": item.get("status"),
            "reporter": item.get("reporter"),
            "assignee": item.get("assignee"),
            "created_at": item.get("created_at"),
            "closed_at": item.get("closed_at"),
            "module": item.get("module"),
            "comments": item.get("comments") or [],
        }



    def _normalize_github(self, item: dict) -> dict:
        user = item.get("user") or {}
        assignee = item.get("assignee") or {}
        labels = self._normalize_labels(item.get("labels") or [])
        return {
            "id": f"GH-{item.get('number')}",
            "title": item.get("title", ""),
            "description": item.get("body") or "",
            "priority": self._extract_priority(labels),
            "severity": self._extract_severity(labels),
            "status": item.get("state"),
            "reporter": user.get("login"),
            "assignee": assignee.get("login"),
            "created_at": item.get("created_at"),
            "closed_at": item.get("closed_at"),
            "module": None,
            "comments": item.get("comments") or [],
        }



    def _normalize_gitlab(self, item: dict) -> dict:
        author = item.get("author") or {}
        assignee = item.get("assignee") or {}
        labels = self._normalize_labels(item.get("labels") or [])
        return {
            "id": f"GL-{item.get('iid')}",
            "title": item.get("title", ""),
            "description": item.get("description") or "",
            "priority": self._extract_priority(labels),
            "severity": self._extract_severity(labels),
            "status": item.get("state"),
            "reporter": author.get("name"),
            "assignee": assignee.get("name"),
            "created_at": item.get("created_at"),
            "closed_at": item.get("closed_at"),
            "module": None,
            "comments": item.get("comments") or [],
        }



    def _normalize_gitee(self, item: dict) -> dict:
        user = item.get("user") or {}
        assignee = item.get("assignee") or {}
        labels = self._normalize_labels(item.get("labels") or [])
        return {
            "id": f"GE-{item.get('number')}",
            "title": item.get("title", ""),
            "description": item.get("body") or "",
            "priority": self._extract_priority(labels),
            "severity": self._extract_severity(labels),
            "status": item.get("state"),
            "reporter": user.get("name") or user.get("login"),
            "assignee": assignee.get("name") or assignee.get("login"),
            "created_at": item.get("created_at"),
            "closed_at": item.get("finished_at") or item.get("closed_at"),
            "module": None,
            "comments": item.get("comments") or [],
        }



    def _normalize_jira(self, item: dict) -> dict:
        fields = item.get("fields", {})
        reporter = fields.get("reporter") or {}
        assignee = fields.get("assignee") or {}
        status = fields.get("status") or {}
        labels = self._normalize_labels(fields.get("labels") or [])
        comments = (fields.get("comment") or {}).get("comments") or item.get("comments") or []
        normalized_comments = [
            {
                "author": (c.get("author") or {}).get("displayName"),
                "content": (c.get("body") or "").__str__(),
                "created_at": c.get("created"),
            }
            for c in comments
        ]
        return {
            "id": item.get("key"),
            "title": fields.get("summary", ""),
            "description": (fields.get("description") or "").__str__(),
            "priority": self._extract_priority(labels, (fields.get("priority", {}) or {}).get("name")),
            "severity": self._extract_severity(labels) or (fields.get("severity", {}) or {}).get("name"),
            "status": status.get("name"),
            "reporter": reporter.get("displayName"),
            "assignee": assignee.get("displayName"),
            "created_at": fields.get("created"),
            "closed_at": fields.get("resolutiondate"),
            "module": None,
            "comments": normalized_comments,
        }




class RepoIngestService:
    def __init__(self):
        self.repo = CodeRepository()
        self.cloner = RepoCloner()

    def read_entities(self, source: str, query: dict | None = None) -> list[dict]:
        query = query or {}
        if source == "sample":
            data_path = Path("data/sample_code_entities.json")
            return json.loads(data_path.read_text(encoding="utf-8"))
        if source in {"git", "github", "gitlab", "gitee"}:
            repo_url = query.get("repo_url")
            name = query.get("name", "repo")
            if not repo_url:
                owner = query.get("owner")
                repo = query.get("repo")
                host = query.get("host")
                repo_url = f"{host or 'https://github.com'}/{owner}/{repo}.git"
            repo_path = self.cloner.clone_or_pull_git(repo_url, name)
            return scan_repo(repo_path)
        if source == "svn":
            repo_url = query.get("repo_url")
            name = query.get("name", "svn_repo")
            repo_path = self.cloner.checkout_svn(repo_url, name)
            return scan_repo(repo_path)
        if source == "file":
            data_path = Path(query["path"])
            return json.loads(data_path.read_text(encoding="utf-8"))
        return []

    def persist(self, entities: list[dict]) -> int:
        return self.repo.save_many(entities)


class DocIngestService:
    def __init__(self):
        self.repo = DocRepository()

    def collect_docs(self, source: str, query: dict | None = None) -> list[dict]:
        query = query or {}
        if source == "sample":
            data_path = Path("data/sample_docs.json")
            return json.loads(data_path.read_text(encoding="utf-8"))
        if source == "paths":
            return scan_docs(query.get("paths", []))
        if source == "file":
            data_path = Path(query["path"])
            return json.loads(data_path.read_text(encoding="utf-8"))
        return []

    def persist(self, docs: list[dict]) -> int:
        return self.repo.save_many(docs)
