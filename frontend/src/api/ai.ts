import request from './request'
import type {
  ExplainChartRequest,
  ExplainChartResponse,
  ChatRequest,
  ChatResponse,
  DashboardSummaryAIRequest,
  DashboardSummaryAIResponse,
} from '@/types/ai'

export function explainChart(data: ExplainChartRequest): Promise<ExplainChartResponse> {
  return request.post('/api/ai/explain-chart', data) as Promise<ExplainChartResponse>
}

export function chatWithAi(data: ChatRequest): Promise<ChatResponse> {
  return request.post('/api/ai/chat', data) as Promise<ChatResponse>
}

export function getDashboardSummaryAi(data?: DashboardSummaryAIRequest): Promise<DashboardSummaryAIResponse> {
  return request.post('/api/ai/dashboard-summary', data || {}) as Promise<DashboardSummaryAIResponse>
}
