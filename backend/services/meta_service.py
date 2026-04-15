from typing import Dict, List

from db.duckdb_conn import get_connection


def get_filter_meta() -> Dict[str, List[str]]:
    """
    返回筛选器可用的元数据列表（去重、非空）。
    """
    conn = get_connection()
    try:
        states = [row[0] for row in conn.execute(
            "SELECT DISTINCT location_state FROM jobs_cleaned WHERE location_state IS NOT NULL ORDER BY location_state"
        ).fetchall()]

        job_levels = [row[0] for row in conn.execute(
            "SELECT DISTINCT job_title_cleaned FROM jobs_cleaned WHERE job_title_cleaned IS NOT NULL ORDER BY job_title_cleaned"
        ).fetchall()]

        company_sizes = [row[0] for row in conn.execute(
            "SELECT DISTINCT company_size FROM jobs_cleaned WHERE company_size IS NOT NULL ORDER BY company_size"
        ).fetchall()]

        industries = [row[0] for row in conn.execute(
            "SELECT DISTINCT industry FROM jobs_cleaned WHERE industry IS NOT NULL ORDER BY industry"
        ).fetchall()]

        return {
            "states": states,
            "job_levels": job_levels,
            "company_sizes": company_sizes,
            "industries": industries,
        }
    finally:
        conn.close()
