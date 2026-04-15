from typing import Dict, Any, List

from db.duckdb_conn import get_connection


def get_dashboard_summary() -> Dict[str, Any]:
    """
    聚合 Dashboard 首页所需的全部摘要数据。
    """
    conn = get_connection()
    try:
        # 1. KPI
        kpi_row = conn.execute(
            """
            SELECT
                COUNT(*) AS total_jobs,
                ROUND(AVG(salary_avg), 1) AS avg_salary,
                COUNT(DISTINCT location_city) AS city_count,
                COUNT(DISTINCT company_name) AS company_count
            FROM jobs_cleaned
            """
        ).fetchone()

        total_jobs = kpi_row[0] or 0
        avg_salary = kpi_row[1] or 0.0
        city_count = kpi_row[2] or 0
        company_count = kpi_row[3] or 0

        # 2. 岗位级别分布
        level_rows = conn.execute(
            """
            SELECT job_title_cleaned, COUNT(*) AS cnt
            FROM jobs_cleaned
            GROUP BY job_title_cleaned
            ORDER BY cnt DESC
            """
        ).fetchall()
        job_level_distribution = [
            {"level": row[0], "count": row[1]} for row in level_rows
        ]

        # 3. 热门城市 TOP 10
        city_rows = conn.execute(
            """
            SELECT
                location_city,
                location_state,
                COUNT(*) AS job_count,
                ROUND(AVG(salary_avg), 1) AS avg_salary
            FROM jobs_cleaned
            WHERE location_city IS NOT NULL
            GROUP BY location_city, location_state
            ORDER BY job_count DESC
            LIMIT 10
            """
        ).fetchall()
        top_cities = [
            {
                "city": row[0],
                "state": row[1],
                "job_count": row[2],
                "avg_salary": row[3] or 0.0,
            }
            for row in city_rows
        ]

        # 4. 热门技能 TOP 10
        skill_rows = conn.execute(
            """
            SELECT
                js.skill_name,
                js.skill_category,
                COUNT(*) AS job_count,
                ROUND(AVG(j.salary_avg), 1) AS avg_salary
            FROM job_skills js
            JOIN jobs_cleaned j ON js.job_id = j.id
            GROUP BY js.skill_name, js.skill_category
            ORDER BY job_count DESC
            LIMIT 10
            """
        ).fetchall()
        top_skills = [
            {
                "skill_name": row[0],
                "skill_category": row[1],
                "job_count": row[2],
                "avg_salary": row[3] or 0.0,
            }
            for row in skill_rows
        ]

        # 5. 薪资统计
        stats_row = conn.execute(
            """
            SELECT
                MIN(salary_avg),
                MAX(salary_avg),
                AVG(salary_avg),
                MEDIAN(salary_avg),
                QUANTILE_CONT(salary_avg, 0.25),
                QUANTILE_CONT(salary_avg, 0.75)
            FROM jobs_cleaned
            WHERE salary_avg IS NOT NULL
            """
        ).fetchone()

        salary_stats = {
            "min": stats_row[0] or 0,
            "max": stats_row[1] or 0,
            "avg": round(stats_row[2], 1) if stats_row[2] else 0.0,
            "median": round(stats_row[3], 1) if stats_row[3] else 0.0,
            "q1": round(stats_row[4], 1) if stats_row[4] else 0.0,
            "q3": round(stats_row[5], 1) if stats_row[5] else 0.0,
        }

        return {
            "kpi": {
                "total_jobs": total_jobs,
                "avg_salary": avg_salary,
                "city_count": city_count,
                "company_count": company_count,
            },
            "job_level_distribution": job_level_distribution,
            "top_cities": top_cities,
            "top_skills": top_skills,
            "salary_stats": salary_stats,
        }
    finally:
        conn.close()
