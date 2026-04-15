import request from './request'
import type { CityOverview, SalaryOverview, SkillsOverview, FilterMeta } from '@/types/chart'

export function getCityOverview(params?: { state?: string; limit?: number }): Promise<CityOverview> {
  return request.get('/api/charts/city-overview', { params }) as Promise<CityOverview>
}

export function getSalaryOverview(params?: {
  job_level?: string
  city?: string
  company_size?: string
  industry?: string
}): Promise<SalaryOverview> {
  return request.get('/api/charts/salary-overview', { params }) as Promise<SalaryOverview>
}

export function getSkillsOverview(params?: { job_level?: string; limit?: number }): Promise<SkillsOverview> {
  return request.get('/api/charts/skills-overview', { params }) as Promise<SkillsOverview>
}

export function getFilterMeta(): Promise<FilterMeta> {
  return request.get('/api/meta/filters') as Promise<FilterMeta>
}
