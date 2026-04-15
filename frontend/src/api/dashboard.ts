import request from './request'
import type { DashboardSummary } from '@/types/api'

export function getDashboardSummary(): Promise<DashboardSummary> {
  return request.get('/api/dashboard/summary') as Promise<DashboardSummary>
}
