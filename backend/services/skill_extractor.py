import re
from typing import List, Tuple

# 预定义技能词典：技能名 -> 技能大类
SKILL_CATEGORIES = {
    # 编程语言
    'Python': 'Programming',
    'Java': 'Programming',
    'SQL': 'Programming',
    'Git': 'Programming',

    # 大数据
    'Spark': 'Big Data',
    'Hadoop': 'Big Data',
    'Kafka': 'Big Data',
    'Airflow': 'Big Data',
    'ETL': 'Data Engineering',

    # 云平台
    'AWS': 'Cloud',
    'Azure': 'Cloud',
    'GCP': 'Cloud',

    # DevOps / 基础设施
    'Docker': 'DevOps',
    'Kubernetes': 'DevOps',
    'Linux': 'DevOps',

    # BI / 可视化
    'Tableau': 'BI',
    'Power BI': 'BI',

    # 数据库
    'PostgreSQL': 'Database',
    'MySQL': 'Database',
    'MongoDB': 'Database',
}

# 为每个技能编译正则（大小写不敏感）
# 单字母技能（如 R）容易产生大量误匹配，因此第一版不纳入
_SKILL_PATTERNS = {}
for skill_name in SKILL_CATEGORIES:
    # Power BI 等多词技能直接用字面匹配，但要确保前后不是字母/数字
    # 使用转义后的技能名，并允许前后是标点、空格、换行、字符串边界
    escaped = re.escape(skill_name)
    pattern = re.compile(r'(?:^|[^\w])' + escaped + r'(?:[^\w]|$)', re.IGNORECASE)
    _SKILL_PATTERNS[skill_name] = pattern


def extract_skills(job_description: str) -> List[Tuple[str, str]]:
    """
    从岗位描述中提取预定义技能标签。
    返回：[(skill_name, skill_category), ...]
    同一技能在一条 JD 中只返回一次。
    """
    if not isinstance(job_description, str) or not job_description.strip():
        return []

    results = []
    found = set()
    for skill_name, pattern in _SKILL_PATTERNS.items():
        if skill_name in found:
            continue
        if pattern.search(job_description):
            category = SKILL_CATEGORIES[skill_name]
            results.append((skill_name, category))
            found.add(skill_name)

    return results
