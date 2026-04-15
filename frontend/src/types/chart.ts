export interface CityJobItem {
  city: string
  state?: string
  job_count: number
  avg_salary: number
}

export interface CityOverview {
  top_cities_by_jobs: CityJobItem[]
  top_cities_by_salary: CityJobItem[]
  city_table: CityJobItem[]
}

export interface SalaryBoxItem {
  level: string
  min: number
  q1: number
  median: number
  q3: number
  max: number
}

export interface SalaryBySizeItem {
  company_size: string
  avg_salary: number
  job_count: number
}

export interface SalaryByIndustryItem {
  industry: string
  avg_salary: number
  job_count: number
}

export interface SalaryStats {
  min: number
  max: number
  avg: number
  median: number
  q1: number
  q3: number
}

export interface SalaryOverview {
  boxplot_by_level: SalaryBoxItem[]
  by_company_size: SalaryBySizeItem[]
  by_industry: SalaryByIndustryItem[]
  salary_stats: SalaryStats
}

export interface SkillItem {
  skill_name: string
  skill_category: string
  job_count: number
  avg_salary: number
}

export interface HeatmapCell {
  x: string
  y: string
  value: number
}

export interface SkillsOverview {
  top_skills: SkillItem[]
  skill_salary_ranking: SkillItem[]
  skills_table: SkillItem[]
  heatmap_data: HeatmapCell[]
  heatmap_x: string[]
  heatmap_y: string[]
}

export interface FilterMeta {
  states: string[]
  job_levels: string[]
  company_sizes: string[]
  industries: string[]
}
