import re
from typing import Optional, Tuple

# 薪资正则：匹配 $80K-$150K，允许中间有空格或没有空格
SALARY_PATTERN = re.compile(r'\$(\d+)K\s*-\s*\$(\d+)K', re.IGNORECASE)


def parse_salary(salary_text: str) -> Tuple[Optional[int], Optional[int]]:
    """
    从 Salary Estimate 文本中提取薪资上下限（单位：千美元/年）。
    示例：
        $80K-$150K (Glassdoor est.) -> (80, 150)
        $82K-$130K(Employer est.)   -> (82, 130)
    返回：
        (salary_min, salary_max)，解析失败则返回 (None, None)
    """
    if not isinstance(salary_text, str):
        return None, None
    match = SALARY_PATTERN.search(salary_text)
    if match:
        min_val = int(match.group(1))
        max_val = int(match.group(2))
        return min_val, max_val
    return None, None


def parse_location(location_text: str) -> Tuple[str, Optional[str], Optional[str]]:
    """
    解析 Location 字段。
    正常格式："Houston, TX" -> (raw, "Houston", "TX")
    异常格式：直接返回 (raw, raw, None)
    """
    if not isinstance(location_text, str):
        return "", None, None
    raw = location_text.strip()
    parts = [p.strip() for p in raw.split(',')]
    if len(parts) >= 2:
        city = parts[0]
        state = parts[1]
        return raw, city, state
    return raw, raw, None


def clean_rating(rating) -> Optional[float]:
    """公司评分：-1 视为缺失（NULL）。"""
    try:
        val = float(rating)
        if val < 0:
            return None
        return val
    except (ValueError, TypeError):
        return None


def clean_size(size_text) -> Optional[str]:
    """公司规模：-1 或 Unknown 视为缺失。"""
    if not isinstance(size_text, str):
        return None
    s = size_text.strip()
    if s in ('-1', 'Unknown', 'unknown', ''):
        return None
    return s


def clean_founded(year) -> Optional[int]:
    """成立年份：-1 视为缺失。"""
    try:
        val = int(year)
        if val < 0:
            return None
        return val
    except (ValueError, TypeError):
        return None


def classify_job_title(job_title: str) -> str:
    """
    基于岗位名称关键词映射到标准化级别。
    匹配顺序：从特定到一般。
    """
    if not isinstance(job_title, str):
        return 'Other'

    title = job_title.strip()
    title_upper = title.upper()

    # 1. 管理岗
    if any(k in title_upper for k in ['MANAGER', 'DIRECTOR']):
        return 'Management'

    # 2. 高级专家/负责人
    if any(k in title_upper for k in ['LEAD', 'PRINCIPAL', 'STAFF']):
        return 'Lead/Principal'

    # 3. 资深岗（注意要在 Data Engineer 之前匹配）
    if any(k in title_upper for k in ['SENIOR', 'SR.']):
        return 'Senior'

    # 4. 机器学习工程师
    if any(k in title_upper for k in ['MACHINE LEARNING', 'ML ENGINEER']):
        return 'ML Engineer'

    # 5. 软件工程师（但要排除含 Data 的，如 Data Software Engineer 极少见，更可能是 Data Engineer 的变体）
    if 'SOFTWARE ENGINEER' in title_upper and 'DATA' not in title_upper:
        return 'Software Engineer'

    # 6. 初级岗
    if any(k in title_upper for k in ['JUNIOR', 'JR.']):
        return 'Junior'

    # 7. 数据工程师（包含 Data Engineer、Big Data Engineer 等）
    if 'DATA ENGINEER' in title_upper:
        return 'Data Engineer'

    return 'Other'
