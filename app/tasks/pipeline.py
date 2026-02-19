from app.services.ingest_service import IssueIngestService, RepoIngestService, DocIngestService
from app.services.graph_service import GraphService


def build_pipeline(issue_source: str = "sample", repo_source: str = "sample", doc_source: str = "sample", query: dict | None = None) -> dict:
    issue_service = IssueIngestService()
    repo_service = RepoIngestService()
    doc_service = DocIngestService()
    query = query or {}

    issues = issue_service.fetch_issues(issue_source, query.get("issues"))
    code_entities = repo_service.read_entities(repo_source, query.get("repo"))
    docs = doc_service.collect_docs(doc_source, query.get("docs"))

    issue_service.persist(issues)
    repo_service.persist(code_entities)
    doc_service.persist(docs)

    graph_nodes, graph_edges = GraphService().build()
    return {
        "issues": len(issues),
        "code_entities": len(code_entities),
        "docs": len(docs),
        "graph_nodes": graph_nodes,
        "graph_edges": graph_edges,
    }

