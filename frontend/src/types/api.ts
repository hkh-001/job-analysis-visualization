export interface KPIModel {
  total_jobs: number
  avg_salary: number
  city_count: number
  company_count: number
}

export interface JobLevelItem {
  level: string
  count: number
}

export interface TopCityItem {
  city: string
  state?: string
  job_count: number
  avg_salary: number
}

export interface TopSkillItem {
  skill_name: string
  skill_category: string
  job_count: number
  avg_salary: number
}

export interface SalaryStats {
  min: number
  max: number
  avg: number
  median: number
  q1: number
  q3: number
}

export interface DashboardSummary {
  kpi: KPIModel
  job_level_distribution: JobLevelItem[]
  top_cities: TopCityItem[]
  top_skills: TopSkillItem[]
  salary_stats: SalaryStats
}

export interface DatasetInspect {
  dataset_path: string
  dataset_exists: boolean
  raw_row_count: number
  raw_columns: string[]
  db_path: string
  db_exists: boolean
  db_initialized: boolean
  jobs_cleaned_count: number
  job_skills_count: number
}

export interface ImportSummary {
  total_rows: number
  imported_rows: number
  salary_parsed_rows: number
  salary_failed_rows: number
  total_skill_tags: number
  unique_skills: number
  duration_ms: number
  success: boolean
  message: string
}
