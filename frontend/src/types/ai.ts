export interface ChatMessage {
  role: string
  content: string
  used_context?: string
}

export interface ExplainChartRequest {
  page: string
  chart_type?: string
  filters?: Record<string, any>
  title?: string
}

export interface ExplainChartResponse {
  success: boolean
  message: string
  analysis_text: string
  used_context?: string
}

export interface ChatRequest {
  message: string
  page: string
  filters?: Record<string, any>
  history?: ChatMessage[]
}

export interface ChatResponse {
  success: boolean
  message: string
  reply: string
  used_context?: string
}

export interface DashboardSummaryAIRequest {
  filters?: Record<string, any>
}

export interface DashboardSummaryAIResponse {
  success: boolean
  message: string
  summary: string
}
