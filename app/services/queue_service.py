import json

import redis

from app.core.config import settings


TASK_LABELS = {
    "build_pipeline_task": "全流程",
    "build_graph_task": "构图",
    "rebuild_graph_task": "全量重构",
    "build_graph_incremental_task": "增量构图",
    "rollback_graph_task": "回滚",
    "train_model_task": "训练模型",
}


class QueueService:
    def __init__(self):
        self._client = None
        if settings.redis_url:
            try:
                self._client = redis.Redis.from_url(settings.redis_url, decode_responses=True)
                self._client.ping()
            except Exception:
                self._client = None

    def status(self) -> dict:
        if not self._client:
            return {"enabled": False, "queue_length": 0}
        queue_length = self._client.llen("celery")
        return {"enabled": True, "queue_length": queue_length}

    def detail(self, limit: int = 10) -> dict:
        if not self._client:
            return {"enabled": False, "queue_length": 0, "tasks": []}
        queue_length = self._client.llen("celery")
        raw_items = self._client.lrange("celery", 0, max(0, limit - 1))
        tasks = [self._parse_task(raw) for raw in raw_items]
        return {"enabled": True, "queue_length": queue_length, "tasks": tasks}

    def _parse_task(self, raw: str) -> dict:
        try:
            payload = json.loads(raw)
        except Exception:
            return {"id": "-", "task": "未知任务", "raw": raw[:160]}

        if not isinstance(payload, dict):
            return {"id": "-", "task": "未知任务", "raw": str(payload)[:160]}

        headers = payload.get("headers") or {}
        task_name = headers.get("task") or "-"
        task_id = headers.get("id") or "-"
        short_name = task_name.split(".")[-1] if task_name else "-"
        task_label = TASK_LABELS.get(short_name, task_name)
        return {
            "id": task_id,
            "task": task_label,
            "name": task_name,
            "args": headers.get("argsrepr") or "-",
            "kwargs": headers.get("kwargsrepr") or "-",
        }

