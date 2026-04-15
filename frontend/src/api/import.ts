import request from './request'
import type { ImportSummary } from '@/types/api'

export function importDefaultDataset(): Promise<ImportSummary> {
  return request.post('/api/import/default') as Promise<ImportSummary>
}
