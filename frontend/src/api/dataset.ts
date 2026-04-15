import request from './request'
import type { DatasetInspect } from '@/types/api'

export function inspectDataset(): Promise<DatasetInspect> {
  return request.get('/api/datasets/inspect') as Promise<DatasetInspect>
}
