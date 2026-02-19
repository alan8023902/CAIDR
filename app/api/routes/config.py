from fastapi import APIRouter
from app.services.config_service import ConfigService

router = APIRouter()


@router.get("/summary")
def config_summary():
    return ConfigService().summary()
