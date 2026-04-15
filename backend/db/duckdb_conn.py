import duckdb
from config import DB_PATH


def get_connection():
    """获取 DuckDB 连接。DuckDB 单连接即可支撑本项目的读写需求。"""
    return duckdb.connect(str(DB_PATH))


def init_database():
    """初始化数据库，创建核心表。若表已存在则跳过。"""
    conn = get_connection()
    try:
        # 主表：清洗后的岗位数据
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS jobs_cleaned (
                id INTEGER PRIMARY KEY,
                job_title VARCHAR,
                job_title_cleaned VARCHAR,
                salary_min INTEGER,
                salary_max INTEGER,
                salary_avg INTEGER,
                job_description TEXT,
                company_name VARCHAR,
                company_rating FLOAT,
                location_raw VARCHAR,
                location_city VARCHAR,
                location_state VARCHAR,
                company_size VARCHAR,
                company_founded INTEGER,
                ownership_type VARCHAR,
                industry VARCHAR,
                sector VARCHAR,
                revenue VARCHAR,
                easy_apply BOOLEAN,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )

        # 技能关联表
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS job_skills (
                id INTEGER PRIMARY KEY,
                job_id INTEGER,
                skill_name VARCHAR,
                skill_category VARCHAR
            )
            """
        )
    finally:
        conn.close()


def reset_database():
    """清空已有数据（开发调试用）。"""
    conn = get_connection()
    try:
        conn.execute("DELETE FROM job_skills")
        conn.execute("DELETE FROM jobs_cleaned")
    finally:
        conn.close()
