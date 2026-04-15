from pathlib import Path
from typing import Dict, Any, List

import pandas as pd

from config import DEFAULT_DATASET_PATH, DB_PATH
from db.duckdb_conn import get_connection


def inspect_dataset() -> Dict[str, Any]:
    """
    检查本地主数据集文件状态以及 DuckDB 数据库中的记录情况。
    """
    dataset_exists = DEFAULT_DATASET_PATH.exists()
    columns: List[str] = []
    raw_row_count = 0

    if dataset_exists:
        try:
            df = pd.read_csv(DEFAULT_DATASET_PATH)
            columns = list(df.columns)
            raw_row_count = len(df)
        except Exception as e:
            columns = [f"Error reading CSV: {e}"]

    db_exists = DB_PATH.exists()
    db_initialized = False
    jobs_count = 0
    skills_count = 0

    if db_exists:
        try:
            conn = get_connection()
            try:
                # 检查表是否存在
                tables = conn.execute(
                    "SELECT table_name FROM information_schema.tables WHERE table_schema='main'"
                ).fetchall()
                table_names = {t[0] for t in tables}
                if 'jobs_cleaned' in table_names and 'job_skills' in table_names:
                    db_initialized = True
                    jobs_count = conn.execute("SELECT COUNT(*) FROM jobs_cleaned").fetchone()[0]
                    skills_count = conn.execute("SELECT COUNT(*) FROM job_skills").fetchone()[0]
            finally:
                conn.close()
        except Exception:
            pass

    return {
        "dataset_path": str(DEFAULT_DATASET_PATH),
        "dataset_exists": dataset_exists,
        "raw_row_count": raw_row_count,
        "raw_columns": columns,
        "db_path": str(DB_PATH),
        "db_exists": db_exists,
        "db_initialized": db_initialized,
        "jobs_cleaned_count": jobs_count,
        "job_skills_count": skills_count,
    }
