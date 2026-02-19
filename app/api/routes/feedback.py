from fastapi import APIRouter
from app.domain.schemas import FeedbackIn
from app.services.feedback_service import FeedbackService

router = APIRouter()


@router.post("")
def submit_feedback(payload: FeedbackIn):
    FeedbackService().submit(payload.defect_id, payload.label)
    return {"status": "ok"}
