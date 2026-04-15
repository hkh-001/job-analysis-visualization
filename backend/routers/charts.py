from typing import Optional
from fastapi import APIRouter, Query

from services.chart_service import get_city_overview, get_salary_overview, get_skills_overview
from models.schemas import CityOverviewResponse, SalaryOverviewResponse, SkillsOverviewResponse

router = APIRouter(prefix="/api/charts", tags=["Charts"])


@router.get("/city-overview", response_model=CityOverviewResponse)
def city_overview(
    state: Optional[str] = Query(None, description="Filter by state abbreviation"),
    limit: int = Query(15, ge=1, le=50),
):
    """城市分析：返回按岗位数和平均薪资排序的城市 TOP N。"""
    data = get_city_overview(state=state, limit=limit)
    return CityOverviewResponse(**data)


@router.get("/salary-overview", response_model=SalaryOverviewResponse)
def salary_overview(
    job_level: Optional[str] = Query(None, description="Filter by job level"),
    city: Optional[str] = Query(None, description="Filter by city"),
    company_size: Optional[str] = Query(None, description="Filter by company size"),
    industry: Optional[str] = Query(None, description="Filter by industry"),
):
    """薪资分析：返回岗位级别箱线图、公司规模/行业平均薪资对比及整体统计。"""
    data = get_salary_overview(
        job_level=job_level,
        city=city,
        company_size=company_size,
        industry=industry,
    )
    return SalaryOverviewResponse(**data)


@router.get("/skills-overview", response_model=SkillsOverviewResponse)
def skills_overview(
    job_level: Optional[str] = Query(None, description="Filter by job level"),
    limit: int = Query(15, ge=1, le=50),
):
    """技能分析：返回热门技能排行、技能薪资排行及技能-级别热力图数据。"""
    data = get_skills_overview(job_level=job_level, limit=limit)
    return SkillsOverviewResponse(**data)
