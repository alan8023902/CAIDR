import os
import sys
from urllib.parse import urlparse
from dotenv import load_dotenv

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from app.repositories.storage import reset_store
from app.services.ingest_service import IssueIngestService, RepoIngestService, DocIngestService
from app.services.graph_service import GraphService



load_dotenv(dotenv_path=os.path.join(ROOT, ".env"), override=True)





def _split_env(name: str) -> list[str]:

    value = os.getenv(name, "")
    return [item.strip() for item in value.split(",") if item.strip()]


def _repo_name_from_url(url: str) -> str:
    path = urlparse(url).path
    name = path.rstrip("/").split("/")[-1]
    return name.replace(".git", "") or "repo"


def _parse_owner_repo(item: str) -> tuple[str, str] | None:
    if "://" in item:
        path = urlparse(item).path.strip("/")
        if path.endswith(".git"):
            path = path[:-4]
        parts = path.split("/")
        if len(parts) >= 2:
            return parts[-2], parts[-1]
        return None
    if "/" in item:
        owner, repo = item.split("/", 1)
        return owner, repo
    return None



def main():
    reset_store()
    issue_service = IssueIngestService()

    repo_service = RepoIngestService()
    doc_service = DocIngestService()

    total_issues = 0
    total_code = 0
    total_docs = 0

    github_repos = _split_env("GITHUB_REPOS")
    gitlab_projects = _split_env("GITLAB_PROJECTS")
    jira_jqls = _split_env("JIRA_JQLS")

    github_pairs: list[tuple[str, str]] = []
    for item in github_repos:
        parsed = _parse_owner_repo(item)
        if parsed:
            github_pairs.append(parsed)
    if not github_pairs:
        owner = os.getenv("GITHUB_OWNER")
        repo = os.getenv("GITHUB_REPO")
        if owner and repo:
            github_pairs.append((owner, repo))

    for owner, repo in github_pairs:
        issues = issue_service.fetch_issues("github", {"owner": owner, "repo": repo, "state": "all"})
        total_issues += issue_service.persist(issues)



    for project in gitlab_projects:
        issues = issue_service.fetch_issues("gitlab", {"project": project, "state": "all"})
        total_issues += issue_service.persist(issues)

    for jql in jira_jqls:
        issues = issue_service.fetch_issues("jira", {"jql": jql})
        total_issues += issue_service.persist(issues)

    git_repos = _split_env("GIT_REPOS")
    svn_repos = _split_env("SVN_REPOS")

    if not git_repos and github_pairs:
        git_repos = [f"https://github.com/{owner}/{repo}.git" for owner, repo in github_pairs]



    for repo_url in git_repos:
        name = _repo_name_from_url(repo_url)
        entities = repo_service.read_entities("git", {"repo_url": repo_url, "name": name})
        total_code += repo_service.persist(entities)


    for repo_url in svn_repos:
        name = _repo_name_from_url(repo_url)
        entities = repo_service.read_entities("svn", {"repo_url": repo_url, "name": name})
        total_code += repo_service.persist(entities)

    doc_paths = _split_env("DOC_PATHS")
    if doc_paths:
        docs = doc_service.collect_docs("paths", {"paths": doc_paths})
        total_docs += doc_service.persist(docs)

    if not (total_issues or total_code or total_docs):
        raise SystemExit("未检测到任何输入来源，请设置环境变量后重试")

    nodes, edges = GraphService().build()
    print({
        "issues": total_issues,
        "code_entities": total_code,
        "docs": total_docs,
        "graph_nodes": nodes,
        "graph_edges": edges,
    })


if __name__ == "__main__":
    main()
