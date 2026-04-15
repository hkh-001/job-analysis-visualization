from fastapi import APIRouter

from services.import_service import import_default_dataset
from models.schemas import ImportSummaryResponse

router = APIRouter(prefix="/api/import", tags=["Import"])


@router.post("/default", response_model=ImportSummaryResponse)
def import_default():
    """触发默认主数据集 DataEngineer.csv 的导入流程。"""
    summary = import_default_dataset(overwrite=True)
    return ImportSummaryResponse(**summary)
