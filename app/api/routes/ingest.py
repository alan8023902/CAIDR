from fastapi import APIRouter
from app.domain.schemas import IssueIn, CodeEntityIn, DocEntityIn
from app.services.ingest_service import IssueIngestService, RepoIngestService, DocIngestService

router = APIRouter()


@router.post("/issues")
def ingest_issues(items: list[IssueIn]):
    service = IssueIngestService()
    count = service.persist([i.model_dump() for i in items])
    return {"count": count}


@router.get("/issues/{issue_id}")
def get_issue(issue_id: str):
    service = IssueIngestService()
    return service.repo.get(issue_id) or {}


@router.post("/issues/pull")
def pull_issues(payload: dict):
    service = IssueIngestService()
    source = payload.get("source", "sample")
    items = service.fetch_issues(source, payload.get("query"))
    count = service.persist(items)
    return {"count": count}



@router.post("/repo")
def ingest_repo(items: list[CodeEntityIn]):
    service = RepoIngestService()
    count = service.persist([i.model_dump() for i in items])
    return {"count": count}


@router.post("/repo/pull")
def pull_repo(payload: dict):
    service = RepoIngestService()
    source = payload.get("source", "sample")
    items = service.read_entities(source, payload.get("query"))
    count = service.persist(items)
    return {"count": count}


@router.post("/docs")
def ingest_docs(items: list[DocEntityIn]):
    service = DocIngestService()
    count = service.persist([i.model_dump() for i in items])
    return {"count": count}


@router.post("/docs/pull")
def pull_docs(payload: dict):
    service = DocIngestService()
    source = payload.get("source", "sample")
    items = service.collect_docs(source, payload.get("query"))
    count = service.persist(items)
    return {"count": count}

