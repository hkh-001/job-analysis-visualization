from typing import Dict, Any, List, Optional

from db.duckdb_conn import get_connection


def _escape_sql(value: str) -> str:
    """对 SQL 字符串值中的单引号进行转义（DuckDB 标准）。"""
    return value.replace("'", "''")


def _build_where_clause(
    state: Optional[str] = None,
    job_level: Optional[str] = None,
    city: Optional[str] = None,
    company_size: Optional[str] = None,
    industry: Optional[str] = None,
    alias: Optional[str] = None,
) -> str:
    """根据筛选参数构建 WHERE 子句。"""
    conditions = []
    prefix = f"{alias}." if alias else ""
    if state:
        conditions.append(f"{prefix}location_state = '{_escape_sql(state)}'")
    if job_level:
        conditions.append(f"{prefix}job_title_cleaned = '{_escape_sql(job_level)}'")
    if city:
        conditions.append(f"{prefix}location_city = '{_escape_sql(city)}'")
    if company_size:
        conditions.append(f"{prefix}company_size = '{_escape_sql(company_size)}'")
    if industry:
        conditions.append(f"{prefix}industry = '{_escape_sql(industry)}'")

    if conditions:
        return " WHERE " + " AND ".join(conditions)
    return ""


def get_city_overview(state: Optional[str] = None, limit: int = 15) -> Dict[str, Any]:
    """城市分析：按岗位数量和平均薪资分别取 TOP N。"""
    conn = get_connection()
    try:
        where = _build_where_clause(state=state)

        # 按岗位数量
        by_jobs = conn.execute(f"""
            SELECT
                location_city,
                location_state,
                COUNT(*) AS job_count,
                ROUND(AVG(salary_avg), 1) AS avg_salary
            FROM jobs_cleaned
            {where}
            GROUP BY location_city, location_state
            ORDER BY job_count DESC
            LIMIT {limit}
        """).fetchall()

        # 按平均薪资（只统计岗位数>=5 的城市，避免极小数干扰）
        by_salary = conn.execute(f"""
            SELECT
                location_city,
                location_state,
                COUNT(*) AS job_count,
                ROUND(AVG(salary_avg), 1) AS avg_salary
            FROM jobs_cleaned
            {where}
            GROUP BY location_city, location_state
            HAVING COUNT(*) >= 5
            ORDER BY avg_salary DESC
            LIMIT {limit}
        """).fetchall()

        city_table = [
            {"city": r[0], "state": r[1], "job_count": r[2], "avg_salary": r[3]}
            for r in by_jobs
        ]

        return {
            "top_cities_by_jobs": city_table,
            "top_cities_by_salary": [
                {"city": r[0], "state": r[1], "job_count": r[2], "avg_salary": r[3]}
                for r in by_salary
            ],
            "city_table": city_table,
        }
    finally:
        conn.close()


def get_salary_overview(
    job_level: Optional[str] = None,
    city: Optional[str] = None,
    company_size: Optional[str] = None,
    industry: Optional[str] = None,
) -> Dict[str, Any]:
    """薪资分析：箱线图（按级别）、公司规模、行业。"""
    conn = get_connection()
    try:
        where = _build_where_clause(job_level=job_level, city=city, company_size=company_size, industry=industry)

        # 箱线图数据：按 job_title_cleaned 分组，取五数概括
        boxplot_rows = conn.execute(f"""
            SELECT
                job_title_cleaned,
                MIN(salary_avg),
                QUANTILE_CONT(salary_avg, 0.25),
                MEDIAN(salary_avg),
                QUANTILE_CONT(salary_avg, 0.75),
                MAX(salary_avg)
            FROM jobs_cleaned
            {where}
            GROUP BY job_title_cleaned
            HAVING COUNT(*) >= 3
            ORDER BY MEDIAN(salary_avg) DESC
        """).fetchall()

        # 公司规模平均薪资
        size_where = where + " AND company_size IS NOT NULL" if where else " WHERE company_size IS NOT NULL"
        size_rows = conn.execute(f"""
            SELECT
                company_size,
                ROUND(AVG(salary_avg), 1) AS avg_salary,
                COUNT(*) AS job_count
            FROM jobs_cleaned
            {size_where}
            GROUP BY company_size
            ORDER BY avg_salary DESC
        """).fetchall()

        # 行业平均薪资 TOP 10
        industry_where = where + " AND industry IS NOT NULL" if where else " WHERE industry IS NOT NULL"
        industry_rows = conn.execute(f"""
            SELECT
                industry,
                ROUND(AVG(salary_avg), 1) AS avg_salary,
                COUNT(*) AS job_count
            FROM jobs_cleaned
            {industry_where}
            GROUP BY industry
            HAVING COUNT(*) >= 3
            ORDER BY avg_salary DESC
            LIMIT 10
        """).fetchall()

        # 整体薪资统计
        stats_where = where + " AND salary_avg IS NOT NULL" if where else " WHERE salary_avg IS NOT NULL"
        stats_row = conn.execute(f"""
            SELECT
                MIN(salary_avg),
                MAX(salary_avg),
                AVG(salary_avg),
                MEDIAN(salary_avg),
                QUANTILE_CONT(salary_avg, 0.25),
                QUANTILE_CONT(salary_avg, 0.75)
            FROM jobs_cleaned
            {stats_where}
        """).fetchone()

        salary_stats = {
            "min": stats_row[0] or 0,
            "max": stats_row[1] or 0,
            "avg": round(stats_row[2], 1) if stats_row[2] else 0.0,
            "median": round(stats_row[3], 1) if stats_row[3] else 0.0,
            "q1": round(stats_row[4], 1) if stats_row[4] else 0.0,
            "q3": round(stats_row[5], 1) if stats_row[5] else 0.0,
        }

        return {
            "boxplot_by_level": [
                {
                    "level": r[0],
                    "min": round(r[1], 1),
                    "q1": round(r[2], 1),
                    "median": round(r[3], 1),
                    "q3": round(r[4], 1),
                    "max": round(r[5], 1),
                }
                for r in boxplot_rows
            ],
            "by_company_size": [
                {"company_size": r[0], "avg_salary": r[1], "job_count": r[2]}
                for r in size_rows
            ],
            "by_industry": [
                {"industry": r[0], "avg_salary": r[1], "job_count": r[2]}
                for r in industry_rows
            ],
            "salary_stats": salary_stats,
        }
    finally:
        conn.close()


def get_skills_overview(job_level: Optional[str] = None, limit: int = 15) -> Dict[str, Any]:
    """技能分析：热门技能、技能薪资、热力图。"""
    conn = get_connection()
    try:
        where_j = _build_where_clause(job_level=job_level, alias="j")

        # 热门技能 TOP N
        top_skills = conn.execute(f"""
            SELECT
                js.skill_name,
                js.skill_category,
                COUNT(*) AS job_count,
                ROUND(AVG(j.salary_avg), 1) AS avg_salary
            FROM job_skills js
            JOIN jobs_cleaned j ON js.job_id = j.id
            {where_j}
            GROUP BY js.skill_name, js.skill_category
            ORDER BY job_count DESC
            LIMIT {limit}
        """).fetchall()

        # 技能平均薪资排行（同上数据源，按薪资排序）
        salary_skills = conn.execute(f"""
            SELECT
                js.skill_name,
                js.skill_category,
                COUNT(*) AS job_count,
                ROUND(AVG(j.salary_avg), 1) AS avg_salary
            FROM job_skills js
            JOIN jobs_cleaned j ON js.job_id = j.id
            {where_j}
            GROUP BY js.skill_name, js.skill_category
            HAVING COUNT(*) >= 5
            ORDER BY avg_salary DESC
            LIMIT {limit}
        """).fetchall()

        # 热力图：技能 × 岗位级别
        # 先取当前筛选下最热门的 8 个技能
        top_skill_names = [row[0] for row in top_skills[:8]]
        heatmap_data = []
        heatmap_x = []
        heatmap_y = []

        if top_skill_names:
            # 获取这些技能对应的岗位级别平均薪资矩阵
            skill_in = "'" + "','".join(top_skill_names) + "'"
            matrix_rows = conn.execute(f"""
                SELECT
                    js.skill_name,
                    j.job_title_cleaned,
                    ROUND(AVG(j.salary_avg), 1) AS avg_salary,
                    COUNT(*) AS job_count
                FROM job_skills js
                JOIN jobs_cleaned j ON js.job_id = j.id
                WHERE js.skill_name IN ({skill_in})
                GROUP BY js.skill_name, j.job_title_cleaned
                HAVING COUNT(*) >= 3
            """).fetchall()

            heatmap_x = sorted(list({r[0] for r in matrix_rows}))
            heatmap_y = sorted(list({r[1] for r in matrix_rows}))

            for r in matrix_rows:
                heatmap_data.append({
                    "x": r[0],  # skill
                    "y": r[1],  # level
                    "value": r[2],
                })

        skills_table = [
            {"skill_name": r[0], "skill_category": r[1], "job_count": r[2], "avg_salary": r[3]}
            for r in top_skills
        ]

        return {
            "top_skills": skills_table,
            "skill_salary_ranking": [
                {"skill_name": r[0], "skill_category": r[1], "job_count": r[2], "avg_salary": r[3]}
                for r in salary_skills
            ],
            "skills_table": skills_table,
            "heatmap_data": heatmap_data,
            "heatmap_x": heatmap_x,
            "heatmap_y": heatmap_y,
        }
    finally:
        conn.close()
