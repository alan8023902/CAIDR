from fastapi import APIRouter
from app.services.train_service import TrainService

router = APIRouter()


@router.post("")
def train_model_endpoint():
    return TrainService().train()

