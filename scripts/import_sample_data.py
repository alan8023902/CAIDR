import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from app.services.ingest_service import IssueIngestService, RepoIngestService, DocIngestService
from app.services.graph_service import GraphService





def main():
    issue_service = IssueIngestService()
    repo_service = RepoIngestService()
    doc_service = DocIngestService()

    issues = issue_service.fetch_issues("sample")
    code_entities = repo_service.read_entities("sample")
    docs = doc_service.collect_docs("sample")

    issue_service.persist(issues)
    repo_service.persist(code_entities)
    doc_service.persist(docs)

    nodes, edges = GraphService().build()
    print({"issues": len(issues), "code_entities": len(code_entities), "docs": len(docs)})
    print({"graph_nodes": nodes, "graph_edges": edges})


if __name__ == "__main__":
    main()
