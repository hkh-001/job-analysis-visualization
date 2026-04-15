from fastapi import APIRouter

from config import APP_VERSION
from db.duckdb_conn import get_connection
from models.schemas import HealthResponse

router = APIRouter(prefix="/api", tags=["Health"])


@router.get("/health", response_model=HealthResponse)
def health_check():
    """检查服务与数据库状态。"""
    db_ready = False
    try:
        conn = get_connection()
        conn.execute("SELECT 1")
        conn.close()
        db_ready = True
    except Exception:
        pass

    return HealthResponse(ok=True, version=APP_VERSION, db_ready=db_ready)
