import importlib.util

from app.core.config import settings


if importlib.util.find_spec("celery"):
    from celery import Celery

    celery_app = Celery(
        "caidr",
        broker=settings.celery_broker_url or settings.redis_url,
        backend=settings.celery_result_backend or settings.redis_url,
        include=["app.tasks.jobs"],
    )

    celery_app.conf.update(
        task_serializer="json",
        result_serializer="json",
        accept_content=["json"],
        timezone="Asia/Shanghai",
        enable_utc=False,
    )

    import app.tasks.jobs  # noqa: F401


else:
    class _SyncResult:
        def __init__(self, result):
            self.id = "sync"
            self.result = result

        def successful(self):
            return True

        @property
        def state(self):
            return "SUCCESS"

    class _DummyCelery:
        def task(self, func):
            def delay(*args, **kwargs):
                return _SyncResult(func(*args, **kwargs))

            func.delay = delay
            return func

    celery_app = _DummyCelery()

