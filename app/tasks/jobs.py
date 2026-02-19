from app.tasks.celery_app import celery_app
from app.tasks.pipeline import build_pipeline
from app.services.graph_service import GraphService
from app.services.train_service import TrainService


@celery_app.task(name="app.tasks.jobs.build_pipeline_task")
def build_pipeline_task(
    issue_source: str = "sample",
    repo_source: str = "sample",
    doc_source: str = "sample",
    query: dict | None = None,
):
    return build_pipeline(issue_source, repo_source, doc_source, query)


@celery_app.task(name="app.tasks.jobs.build_graph_task")
def build_graph_task():
    nodes, edges = GraphService().build()
    return {"nodes": nodes, "edges": edges}


@celery_app.task(name="app.tasks.jobs.rebuild_graph_task")
def rebuild_graph_task():
    nodes, edges = GraphService().rebuild()
    return {"nodes": nodes, "edges": edges}


@celery_app.task(name="app.tasks.jobs.build_graph_incremental_task")
def build_graph_incremental_task(batch_size: int = 200, force: bool = False):
    nodes, edges = GraphService().build_incremental(batch_size, force)
    return {"nodes": nodes, "edges": edges}



@celery_app.task(name="app.tasks.jobs.rollback_graph_task")
def rollback_graph_task():
    return GraphService().rollback()



@celery_app.task(name="app.tasks.jobs.train_model_task")
def train_model_task():
    return TrainService().train()

