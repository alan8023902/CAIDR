import importlib.util

from datetime import datetime

from fastapi import APIRouter

from app.services.queue_service import QueueService
from app.tasks.celery_app import celery_app
from app.tasks.jobs import (
    build_pipeline_task,
    build_graph_task,
    rebuild_graph_task,
    build_graph_incremental_task,
    rollback_graph_task,
    train_model_task,
)



if importlib.util.find_spec("celery"):
    from celery.result import AsyncResult
else:
    AsyncResult = None


router = APIRouter()


TASK_REGISTRY = []


def register_task(task_id: str, task_type: str):
    TASK_REGISTRY.insert(
        0,
        {
            "id": task_id,
            "type": task_type,
            "status": "SUBMITTED",
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        },
    )
    del TASK_REGISTRY[20:]


def resolve_task_state(task_id: str) -> str:
    if not AsyncResult:
        return "UNKNOWN"
    return AsyncResult(task_id).state


def format_task_output(value) -> str:
    if value is None:
        return "-"
    try:
        if isinstance(value, (dict, list)):
            import json

            return json.dumps(value, ensure_ascii=False, indent=2)
    except Exception:
        pass
    return str(value)


def resolve_task_detail(task_id: str) -> dict:
    if not AsyncResult:
        return {"status": "UNKNOWN", "result": "-", "error": None}
    result = AsyncResult(task_id)
    if result.successful():
        return {"status": result.state, "result": format_task_output(result.result), "error": None}
    error_message = None
    if result.traceback:
        error_message = result.traceback
    elif result.result:
        error_message = str(result.result)
    return {
        "status": result.state,
        "result": "-",
        "error": error_message or "任务失败，未返回错误详情",
    }



def worker_status() -> dict:
    if not hasattr(celery_app, "control"):
        return {"available": False, "workers": []}
    try:
        inspector = celery_app.control.inspect()
        ping = inspector.ping() or {}
        active = inspector.active() or {}
        stats = inspector.stats() or {}
        worker_names = set(ping.keys()) | set(active.keys()) | set(stats.keys())
        workers = []
        for name in sorted(worker_names):
            workers.append({
                "name": name,
                "status": "online" if name in ping else "unknown",
                "active": len(active.get(name, [])),
            })
        return {"available": True, "workers": workers}
    except Exception:
        return {"available": True, "workers": []}


@router.post("/pipeline")
def submit_pipeline(payload: dict):

    task = build_pipeline_task.delay(
        payload.get("issue_source", "sample"),
        payload.get("repo_source", "sample"),
        payload.get("doc_source", "sample"),
        payload.get("query"),
    )
    register_task(task.id, "全流程")
    return {"task_id": task.id}



@router.post("/graph/build")
def submit_graph_build():
    task = build_graph_task.delay()
    register_task(task.id, "构图")
    return {"task_id": task.id}



@router.post("/graph/rebuild")
def submit_graph_rebuild():
    task = rebuild_graph_task.delay()
    register_task(task.id, "全量重构")
    return {"task_id": task.id}



@router.post("/graph/incremental")
def submit_graph_incremental(batch_size: int = 200, force: bool = False):
    task = build_graph_incremental_task.delay(batch_size, force)
    register_task(task.id, "增量构图")
    return {"task_id": task.id}




@router.post("/graph/rollback")
def submit_graph_rollback():
    task = rollback_graph_task.delay()
    register_task(task.id, "回滚")
    return {"task_id": task.id}




@router.post("/train")
def submit_train():
    task = train_model_task.delay()
    register_task(task.id, "训练模型")
    return {"task_id": task.id}



@router.get("/status/{task_id}")
def task_status(task_id: str):
    if not AsyncResult:
        return {"task_id": task_id, "state": "UNKNOWN", "result": None, "error": None}
    result = AsyncResult(task_id)
    if result.successful():
        return {"task_id": task_id, "state": result.state, "result": result.result, "error": None}
    error_message = None
    if result.traceback:
        error_message = result.traceback
    elif result.result:
        error_message = str(result.result)
    return {
        "task_id": task_id,
        "state": result.state,
        "result": None,
        "error": error_message or "任务失败，未返回错误详情",
    }




@router.get("/recent")
def recent_tasks():
    tasks = []
    for item in TASK_REGISTRY:
        detail = resolve_task_detail(item["id"])
        tasks.append(
            {
                **item,
                "status": detail["status"],
                "result": detail["result"],
                "error": detail["error"],
                "summary": detail["result"] if detail["result"] != "-" else detail["error"],
            }
        )

    return {"tasks": tasks}




@router.get("/queue/detail")
def queue_detail(limit: int = 10):
    return QueueService().detail(limit)


@router.get("/workers")
def workers():
    return worker_status()


@router.get("/queue")
def queue_status():
    return QueueService().status()


