from fastapi import APIRouter

from services.dataset_service import inspect_dataset
from models.schemas import DatasetInspectResponse

router = APIRouter(prefix="/api/datasets", tags=["Datasets"])


@router.get("/inspect", response_model=DatasetInspectResponse)
def inspect():
    """返回当前主数据集与数据库状态。"""
    result = inspect_dataset()
    return DatasetInspectResponse(**result)
