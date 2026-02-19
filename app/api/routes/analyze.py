from fastapi import APIRouter, Query
from app.services.impact_service import ImpactService
from app.services.priority_service import PriorityService
from app.services.idea_service import RepairIdeaService

router = APIRouter()


@router.get("/impact")
def impact(code_entity_id: str, depth: int = Query(2, ge=1, le=6)):
    return ImpactService().analyze(code_entity_id, depth)


@router.get("/priority")
def priority(defect_id: str):
    return PriorityService().score(defect_id)


@router.get("/idea")
def idea(defect_id: str):
    return RepairIdeaService().generate(defect_id)
