from fastapi import APIRouter

from services.meta_service import get_filter_meta
from models.schemas import FilterMetaResponse

router = APIRouter(prefix="/api/meta", tags=["Meta"])


@router.get("/filters", response_model=FilterMetaResponse)
def filters():
    """返回筛选器可用的元数据列表（州、岗位级别、公司规模、行业）。"""
    data = get_filter_meta()
    return FilterMetaResponse(**data)
