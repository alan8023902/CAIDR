from fastapi import APIRouter
from app.services.metrics_service import MetricsService

router = APIRouter()


@router.get("/summary")
def summary():
    return MetricsService().compute_summary()
