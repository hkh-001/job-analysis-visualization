from typing import List, Dict, Any, Optional
from pydantic import BaseModel


# ==================== Health ====================
class HealthResponse(BaseModel):
    ok: bool
    version: str
    db_ready: bool


# ==================== Dataset Inspect ====================
class DatasetInspectResponse(BaseModel):
    dataset_path: str
    dataset_exists: bool
    raw_row_count: int
    raw_columns: List[str]
    db_path: str
    db_exists: bool
    db_initialized: bool
    jobs_cleaned_count: int
    job_skills_count: int


# ==================== Import ====================
class ImportSummaryResponse(BaseModel):
    total_rows: int
    imported_rows: int
    salary_parsed_rows: int
    salary_failed_rows: int
    total_skill_tags: int
    unique_skills: int
    duration_ms: int
    success: bool
    message: str


# ==================== Dashboard ====================
class KPIModel(BaseModel):
    total_jobs: int
    avg_salary: float
    city_count: int
    company_count: int


class JobLevelItem(BaseModel):
    level: str
    count: int


class TopCityItem(BaseModel):
    city: str
    state: Optional[str]
    job_count: int
    avg_salary: float


class TopSkillItem(BaseModel):
    skill_name: str
    skill_category: str
    job_count: int
    avg_salary: float


class SalaryStats(BaseModel):
    min: int
    max: int
    avg: float
    median: float
    q1: float
    q3: float


class DashboardSummaryResponse(BaseModel):
    kpi: KPIModel
    job_level_distribution: List[JobLevelItem]
    top_cities: List[TopCityItem]
    top_skills: List[TopSkillItem]
    salary_stats: SalaryStats


# ==================== Charts ====================
class CityJobItem(BaseModel):
    city: str
    state: Optional[str]
    job_count: int
    avg_salary: float


class CityOverviewResponse(BaseModel):
    top_cities_by_jobs: List[CityJobItem]
    top_cities_by_salary: List[CityJobItem]
    city_table: List[CityJobItem]


class SalaryBoxItem(BaseModel):
    level: str
    min: float
    q1: float
    median: float
    q3: float
    max: float


class SalaryBySizeItem(BaseModel):
    company_size: str
    avg_salary: float
    job_count: int


class SalaryByIndustryItem(BaseModel):
    industry: str
    avg_salary: float
    job_count: int


class SalaryOverviewResponse(BaseModel):
    boxplot_by_level: List[SalaryBoxItem]
    by_company_size: List[SalaryBySizeItem]
    by_industry: List[SalaryByIndustryItem]
    salary_stats: SalaryStats


class SkillItem(BaseModel):
    skill_name: str
    skill_category: str
    job_count: int
    avg_salary: float


class HeatmapCell(BaseModel):
    x: str
    y: str
    value: float


class SkillsOverviewResponse(BaseModel):
    top_skills: List[SkillItem]
    skill_salary_ranking: List[SkillItem]
    skills_table: List[SkillItem]
    heatmap_data: List[HeatmapCell]
    heatmap_x: List[str]
    heatmap_y: List[str]


# ==================== Meta / Filters ====================
class FilterMetaResponse(BaseModel):
    states: List[str]
    job_levels: List[str]
    company_sizes: List[str]
    industries: List[str]


# ==================== AI ====================
class PingAIResponse(BaseModel):
    success: bool
    message: str
    response_preview: str
class ExplainChartRequest(BaseModel):
    page: str
    chart_type: Optional[str] = None
    filters: Optional[Dict[str, Any]] = None
    title: Optional[str] = None


class ExplainChartResponse(BaseModel):
    success: bool
    message: str
    analysis_text: str
    used_context: Optional[str] = None


class ChatMessage(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    message: str
    page: str
    filters: Optional[Dict[str, Any]] = None
    history: Optional[List[ChatMessage]] = None


class ChatResponse(BaseModel):
    success: bool
    message: str
    reply: str
    used_context: Optional[str] = None


class DashboardSummaryAIRequest(BaseModel):
    filters: Optional[Dict[str, Any]] = None


class DashboardSummaryAIResponse(BaseModel):
    success: bool
    message: str
    summary: str
