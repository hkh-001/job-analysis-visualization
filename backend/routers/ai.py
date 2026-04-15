from typing import Optional, List
from fastapi import APIRouter

from services.ai_service import explain_chart, chat, dashboard_summary, ping_kimi
from models.schemas import (
    ExplainChartRequest,
    ExplainChartResponse,
    ChatRequest,
    ChatResponse,
    DashboardSummaryAIRequest,
    DashboardSummaryAIResponse,
    PingAIResponse,
)

router = APIRouter(prefix="/api/ai", tags=["AI"])


@router.get("/ping", response_model=PingAIResponse)
def ping_endpoint():
    """最小鉴权测试：验证 Kimi API Key 是否可用。"""
    result = ping_kimi()
    return PingAIResponse(**result)


@router.post("/explain-chart", response_model=ExplainChartResponse)
def explain_chart_endpoint(req: ExplainChartRequest):
    """基于当前页面和筛选条件，调用 Kimi 解释图表/数据。"""
    result = explain_chart(
        page=req.page,
        chart_type=req.chart_type,
        filters=req.filters,
        title=req.title,
    )
    return ExplainChartResponse(**result)


@router.post("/chat", response_model=ChatResponse)
def chat_endpoint(req: ChatRequest):
    """基于系统数据的 AI 事实问答。"""
    history = req.history or []
    history_dicts = [{"role": h.role, "content": h.content} for h in history]
    result = chat(
        message=req.message,
        page=req.page,
        filters=req.filters,
        history=history_dicts,
    )
    return ChatResponse(**result)


@router.post("/dashboard-summary", response_model=DashboardSummaryAIResponse)
def dashboard_summary_endpoint(req: DashboardSummaryAIRequest):
    """为 Dashboard 生成 AI 总结。"""
    result = dashboard_summary(filters=req.filters)
    return DashboardSummaryAIResponse(**result)
