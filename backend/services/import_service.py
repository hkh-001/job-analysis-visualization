import time
from typing import Dict, Any, List, Tuple

import pandas as pd

from config import DEFAULT_DATASET_PATH
from db.duckdb_conn import get_connection
from services.clean_service import (
    parse_salary,
    parse_location,
    clean_rating,
    clean_size,
    clean_founded,
    classify_job_title,
)
from services.skill_extractor import extract_skills


def import_default_dataset(overwrite: bool = True) -> Dict[str, Any]:
    """
    将默认主数据集 DataEngineer.csv 读取、清洗并写入 DuckDB。
    使用 pandas 向量化清洗 + DuckDB 批量注册写入，提升性能。
    返回导入摘要。
    """
    start_time = time.time()

    # 1. 读取 CSV
    df = pd.read_csv(DEFAULT_DATASET_PATH)
    total_rows = len(df)

    # 2. 薪资解析（向量化）
    parsed_salaries = df['Salary Estimate'].apply(parse_salary)
    df['salary_min'] = parsed_salaries.apply(lambda x: x[0])
    df['salary_max'] = parsed_salaries.apply(lambda x: x[1])
    df['salary_avg'] = ((df['salary_min'] + df['salary_max']) // 2).astype('Int64')

    salary_parsed = df['salary_min'].notna().sum()
    salary_failed = total_rows - salary_parsed

    # 3. 城市解析（向量化）
    parsed_locations = df['Location'].apply(parse_location)
    df['location_raw'] = parsed_locations.apply(lambda x: x[0])
    df['location_city'] = parsed_locations.apply(lambda x: x[1])
    df['location_state'] = parsed_locations.apply(lambda x: x[2])

    # 4. 其他清洗（向量化）
    df['company_rating'] = df['Rating'].apply(clean_rating)
    df['company_size'] = df['Size'].apply(clean_size)
    df['company_founded'] = df['Founded'].apply(clean_founded).astype('Int64')
    df['job_title_cleaned'] = df['Job Title'].apply(classify_job_title)

    # 5. Easy Apply 转布尔
    df['easy_apply'] = df['Easy Apply'].astype(str).str.strip().str.upper().isin(['TRUE', '1', 'YES'])

    # 6. 组装清洗后的主表 DataFrame（列名与顺序需与 DuckDB 表一致）
    df_cleaned = pd.DataFrame({
        'id': range(1, total_rows + 1),
        'job_title': df['Job Title'],
        'job_title_cleaned': df['job_title_cleaned'],
        'salary_min': df['salary_min'].astype('Int64'),
        'salary_max': df['salary_max'].astype('Int64'),
        'salary_avg': df['salary_avg'],
        'job_description': df['Job Description'],
        'company_name': df['Company Name'],
        'company_rating': df['company_rating'].astype('Float64'),
        'location_raw': df['location_raw'],
        'location_city': df['location_city'],
        'location_state': df['location_state'],
        'company_size': df['company_size'],
        'company_founded': df['company_founded'],
        'ownership_type': df['Type of ownership'],
        'industry': df['Industry'],
        'sector': df['Sector'],
        'revenue': df['Revenue'],
        'easy_apply': df['easy_apply'],
    })

    # 7. 技能提取（逐行，因为 JD 是长文本，正则匹配难以完全向量化）
    skill_records: List[Tuple[int, str, str]] = []
    for idx, jd in df['Job Description'].items():
        job_id = idx + 1
        skills = extract_skills(str(jd))
        for skill_name, skill_category in skills:
            skill_records.append((job_id, skill_name, skill_category))

    # 8. 写入 DuckDB（使用注册表方式批量插入，远快于 executemany）
    conn = get_connection()
    try:
        if overwrite:
            conn.execute("DELETE FROM job_skills")
            conn.execute("DELETE FROM jobs_cleaned")

        # 插入 jobs_cleaned（显式指定 19 个列，created_at 由数据库默认值填充）
        conn.register('jobs_df', df_cleaned)
        conn.execute("""
            INSERT INTO jobs_cleaned (
                id, job_title, job_title_cleaned, salary_min, salary_max, salary_avg,
                job_description, company_name, company_rating, location_raw,
                location_city, location_state, company_size, company_founded,
                ownership_type, industry, sector, revenue, easy_apply
            ) SELECT * FROM jobs_df
        """)
        conn.unregister('jobs_df')

        # 插入 job_skills
        if skill_records:
            df_skills = pd.DataFrame(skill_records, columns=['job_id', 'skill_name', 'skill_category'])
            df_skills['id'] = range(1, len(df_skills) + 1)
            # 调整列顺序与表一致
            df_skills = df_skills[['id', 'job_id', 'skill_name', 'skill_category']]
            conn.register('skills_df', df_skills)
            conn.execute("INSERT INTO job_skills SELECT * FROM skills_df")
            conn.unregister('skills_df')
    finally:
        conn.close()

    duration_ms = int((time.time() - start_time) * 1000)
    unique_skills = len(set(s[1] for s in skill_records))

    return {
        "total_rows": total_rows,
        "imported_rows": len(df_cleaned),
        "salary_parsed_rows": int(salary_parsed),
        "salary_failed_rows": int(salary_failed),
        "total_skill_tags": len(skill_records),
        "unique_skills": unique_skills,
        "duration_ms": duration_ms,
        "success": True,
        "message": "Default dataset imported successfully.",
    }
