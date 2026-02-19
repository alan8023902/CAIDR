from fastapi import APIRouter
from app.services.graph_service import GraphService

router = APIRouter()


@router.post("/build")
def build_graph():
    nodes, edges = GraphService().build()
    return {"nodes": nodes, "edges": edges}


@router.post("/rebuild")
def rebuild_graph():
    nodes, edges = GraphService().rebuild()
    return {"nodes": nodes, "edges": edges}


@router.post("/build_incremental")
def build_incremental(batch_size: int = 200, force: bool = False):
    nodes, edges = GraphService().build_incremental(batch_size, force)
    return {"nodes": nodes, "edges": edges}


@router.post("/incremental")
def build_incremental_alias(batch_size: int = 200, force: bool = False):
    nodes, edges = GraphService().build_incremental(batch_size, force)
    return {"nodes": nodes, "edges": edges}



@router.post("/rollback")
def rollback_graph():
    return GraphService().rollback()




@router.get("/preview")
def preview_graph(limit: int = 200):
    return GraphService().preview(limit)

