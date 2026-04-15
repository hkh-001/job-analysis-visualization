from fastapi import APIRouter

from services.dashboard_service import get_dashboard_summary
from models.schemas import DashboardSummaryResponse

router = APIRouter(prefix="/api/dashboard", tags=["Dashboard"])


@router.get("/summary", response_model=DashboardSummaryResponse)
def summary():
    """返回 Dashboard 首页所需的完整聚合数据。"""
    data = get_dashboard_summary()
    return DashboardSummaryResponse(**data)
