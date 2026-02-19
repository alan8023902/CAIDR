from fastapi import APIRouter, Query
from app.services.recommend_service import CodeRecommendService, SolutionRecommendService

router = APIRouter()


@router.get("/code")
def recommend_code(defect_id: str, top_k: int = Query(5, ge=1, le=50)):
    service = CodeRecommendService()
    return service.recommend(defect_id, top_k)


@router.get("/solution")
def recommend_solution(defect_id: str, top_k: int = Query(5, ge=1, le=50)):
    service = SolutionRecommendService()
    return service.recommend(defect_id, top_k)
