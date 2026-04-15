import json
import os
import time
from typing import Dict, Any, List, Optional

from openai import OpenAI, AuthenticationError, APITimeoutError, APIConnectionError, RateLimitError

from config import KIMI_API_KEY_FILE, KIMI_BASE_URL, KIMI_MODEL, AI_REQUEST_TIMEOUT, AI_MAX_TOKENS
from services.dashboard_service import get_dashboard_summary
from services.chart_service import get_city_overview, get_salary_overview, get_skills_overview
from services.dataset_service import inspect_dataset
from db.duckdb_conn import get_connection


def _load_api_key() -> str:
    """
    从文件读取 Kimi API Key。
    使用 utf-8-sig 自动去除 Windows BOM，并进行基础内容校验。
    """
    if not KIMI_API_KEY_FILE.exists():
        raise FileNotFoundError(
            f"Kimi API Key 文件不存在: {KIMI_API_KEY_FILE}. "
            f"请在项目根目录创建 api_key.txt 并写入有效 Key。"
        )

    # utf-8-sig 会自动跳过 UTF-8 BOM
    key = KIMI_API_KEY_FILE.read_text(encoding="utf-8-sig").strip()

    if not key:
        raise ValueError(
            f"Kimi API Key 文件内容为空: {KIMI_API_KEY_FILE}. "
            f"请写入有效 Key 后重试。"
        )

    # 基础占位符检测
    placeholder_hints = ["$MOONSHOT", "MOONSHOT_API_KEY", "api_key=", "your_api_key", "<api_key>"]
    lower_key = key.lower()
    for hint in placeholder_hints:
        if hint.lower() in lower_key:
            raise ValueError(
                f"Kimi API Key 文件内容看起来是占位符模板（包含 '{hint}'）。"
                f"请在 {KIMI_API_KEY_FILE} 中写入真实 Key。"
            )

    # 去掉常见的首尾引号（单/双引号）
    if (key.startswith('"') and key.endswith('"')) or (key.startswith("'") and key.endswith("'")):
        key = key[1:-1].strip()

    # 安全调试信息（只打印长度和掩码）
    masked = key[:4] + "****" + key[-4:] if len(key) >= 8 else "****"
    print(f"[DEBUG] Loaded Kimi API Key: length={len(key)}, masked={masked}")

    return key


def _get_client() -> OpenAI:
    """
    获取 OpenAI 客户端（Kimi）。
    当前阶段每次调用都新建 client，避免 key 替换后缓存旧值导致调试困难。
    """
    api_key = _load_api_key()
    return OpenAI(
        api_key=api_key,
        base_url=KIMI_BASE_URL,
        timeout=AI_REQUEST_TIMEOUT,
    )


def _load_prompt_template(name: str) -> str:
    """加载 prompt 模板文件。基于当前文件位置直接定位 backend/prompts。"""
    current_dir = os.path.dirname(os.path.abspath(__file__))
    prompt_path = os.path.abspath(os.path.join(current_dir, "..", "prompts", f"{name}.txt"))
    if not os.path.exists(prompt_path):
        raise FileNotFoundError(f"Prompt 模板文件不存在: {prompt_path}")
    with open(prompt_path, "r", encoding="utf-8") as f:
        return f.read()


def _get_total_jobs() -> int:
    """快速获取当前总岗位数。"""
    try:
        conn = get_connection()
        count = conn.execute("SELECT COUNT(*) FROM jobs_cleaned").fetchone()[0]
        conn.close()
        return count or 0
    except Exception:
        return 0


def _format_filters(filters: Optional[Dict[str, Any]]) -> str:
    if not filters:
        return "无"
    items = []
    for k, v in filters.items():
        if v is not None and str(v).strip() != "":
            items.append(f"{k}={v}")
    return ", ".join(items) if items else "无"


def _kimi_chat_completion(system_prompt: str, user_prompt: str) -> str:
    """调用 Kimi API 生成文本，并分类常见错误。"""
    try:
        client = _get_client()
        response = client.chat.completions.create(
            model=KIMI_MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            max_tokens=AI_MAX_TOKENS,
            temperature=1.0,
        )
        content = response.choices[0].message.content
        if content is None:
            raise RuntimeError("Kimi 返回了空内容，请稍后重试。")
        return content
    except AuthenticationError as e:
        raise RuntimeError(
            "Kimi API 鉴权失败（401）。可能原因："
            "1) api_key.txt 中的 Key 无效或已过期；"
            "2) Key 文件内容包含隐藏字符或占位符。"
            f"原始信息：{getattr(e, 'message', str(e))}"
        )
    except APITimeoutError as e:
        raise RuntimeError(f"Kimi API 请求超时（{AI_REQUEST_TIMEOUT}秒），请检查网络后重试。")
    except APIConnectionError as e:
        raise RuntimeError("无法连接到 Kimi API，请检查网络连接。")
    except RateLimitError as e:
        raise RuntimeError("Kimi API 请求过于频繁（429），请稍后再试。")
    except Exception as e:
        raise RuntimeError(f"Kimi API 调用异常：{str(e)}")


def _friendly_error_message(error_str: str) -> str:
    """将底层异常转换为用户友好的中文提示。"""
    lower = error_str.lower()
    if "鉴权失败" in lower or "401" in lower:
        return "当前 AI 功能配置异常（鉴权失败），请联系管理员检查 API Key。"
    if "429" in lower or "过于频繁" in lower:
        return "当前 AI 服务过于繁忙，请稍后再试。"
    if "超时" in lower:
        return "当前 AI 服务响应超时，请检查网络后重试。"
    if "无法连接" in lower:
        return "无法连接到 AI 服务，请检查网络连接。"
    if "文件不存在" in lower or "内容为空" in lower or "占位符" in lower:
        return "当前 AI 功能暂时不可用，请联系管理员检查配置。"
    if "数据不足" in lower or "为空" in lower or "空内容" in lower:
        return "当前筛选条件下数据不足，无法生成可靠结论。"
    return "当前 AI 服务繁忙，请稍后再试。"


def _gather_data_for_page(page: str, filters: Optional[Dict[str, Any]]) -> tuple[str, str]:
    """
    根据页面和筛选条件获取聚合数据摘要。
    返回：(data_summary_json, used_context_text)
    """
    f = filters or {}
    if page == "dashboard":
        data = get_dashboard_summary()
        summary = {
            "kpi": data["kpi"],
            "top_3_levels": data["job_level_distribution"][:3],
            "top_3_cities": data["top_cities"][:3],
            "top_3_skills": data["top_skills"][:3],
            "salary_stats": data["salary_stats"],
        }
        return json.dumps(summary, ensure_ascii=False, indent=2), "Dashboard 汇总数据"

    if page == "city":
        state = f.get("state")
        data = get_city_overview(state=state, limit=10)
        summary = {
            "top_cities_by_jobs": data["top_cities_by_jobs"][:5],
            "top_cities_by_salary": data["top_cities_by_salary"][:5],
        }
        ctx = f"城市分析数据 (state={state or '全部'})"
        return json.dumps(summary, ensure_ascii=False, indent=2), ctx

    if page == "salary":
        data = get_salary_overview(
            job_level=f.get("job_level"),
            city=f.get("city"),
            company_size=f.get("company_size"),
            industry=f.get("industry"),
        )
        summary = {
            "boxplot_levels": [item["level"] for item in data["boxplot_by_level"]],
            "by_company_size_top3": data["by_company_size"][:3],
            "by_industry_top3": data["by_industry"][:3],
            "salary_stats": data["salary_stats"],
        }
        ctx = f"薪资分析数据 (filters={_format_filters(f)})"
        return json.dumps(summary, ensure_ascii=False, indent=2), ctx

    if page == "skills":
        job_level = f.get("job_level")
        data = get_skills_overview(job_level=job_level, limit=10)
        summary = {
            "top_skills": data["top_skills"][:5],
            "skill_salary_ranking": data["skill_salary_ranking"][:5],
        }
        ctx = f"技能分析数据 (job_level={job_level or '全部'})"
        return json.dumps(summary, ensure_ascii=False, indent=2), ctx

    # 兜底：返回数据集基础信息
    info = inspect_dataset()
    summary = {
        "total_jobs": info["jobs_cleaned_count"],
        "total_skills": info["job_skills_count"],
    }
    return json.dumps(summary, ensure_ascii=False, indent=2), "数据集基础信息"


def _classify_intent(message: str) -> str:
    """简单意图分类。"""
    msg = message.lower()
    if any(k in msg for k in ["薪资", "工资", "salary", "收入", "薪水"]):
        return "salary"
    if any(k in msg for k in ["城市", "地点", "city", "地区", "地方"]):
        return "city"
    if any(k in msg for k in ["技能", "技术", "skill", "会什么", "掌握"]):
        return "skills"
    if any(k in msg for k in ["总结", "summary", "概况", "概览", "看板"]):
        return "dashboard"
    return "general"


def explain_chart(page: str, chart_type: Optional[str], filters: Optional[Dict[str, Any]], title: Optional[str]) -> Dict[str, Any]:
    """解释当前图表/页面。"""
    try:
        total_jobs = _get_total_jobs()
        data_summary, used_context = _gather_data_for_page(page, filters)
        template = _load_prompt_template("chart_explain")

        # 构造额外上下文信息
        extra_ctx = f"当前页面: {page}\n"
        if chart_type:
            extra_ctx += f"图表类型: {chart_type}\n"
        if title:
            extra_ctx += f"图表标题: {title}\n"
        extra_ctx += f"筛选条件: {_format_filters(filters)}\n"

        prompt = template.format(
            total_jobs=total_jobs,
            filters_text=_format_filters(filters),
            page_name=page,
            data_summary=data_summary,
        )
        # 把 extra_ctx 附加到 user prompt 前，让模型明确知道当前场景
        full_user_prompt = extra_ctx + "\n" + prompt

        start_time = time.time()
        analysis = _kimi_chat_completion("你是一个专业的数据分析师。", full_user_prompt)
        elapsed = time.time() - start_time
        print(f"[EXPLAIN] done in {elapsed:.1f}s")
        return {
            "success": True,
            "message": "分析完成",
            "analysis_text": analysis.strip(),
            "used_context": used_context,
        }
    except FileNotFoundError as e:
        return {"success": False, "message": _friendly_error_message(str(e)), "analysis_text": "", "used_context": None}
    except ValueError as e:
        return {"success": False, "message": _friendly_error_message(str(e)), "analysis_text": "", "used_context": None}
    except RuntimeError as e:
        return {"success": False, "message": _friendly_error_message(str(e)), "analysis_text": "", "used_context": None}
    except Exception as e:
        return {"success": False, "message": _friendly_error_message(str(e)), "analysis_text": "", "used_context": None}


def chat(message: str, page: str, filters: Optional[Dict[str, Any]], history: Optional[List[Dict[str, str]]]) -> Dict[str, Any]:
    """基于数据的事实问答。"""
    start_time = time.time()
    try:
        total_jobs = _get_total_jobs()
        intent = _classify_intent(message)

        # 根据意图选择最有价值的数据摘要
        if intent == "salary":
            data = get_salary_overview(
                job_level=filters.get("job_level") if filters else None,
                city=filters.get("city") if filters else None,
                company_size=filters.get("company_size") if filters else None,
                industry=filters.get("industry") if filters else None,
            )
            summary = {
                "salary_stats": data["salary_stats"],
                "by_company_size_top3": data["by_company_size"][:3],
                "by_industry_top3": data["by_industry"][:3],
            }
            used_context = "薪资分析数据"
        elif intent == "city":
            state = filters.get("state") if filters else None
            data = get_city_overview(state=state, limit=5)
            summary = {
                "top_cities_by_jobs": data["top_cities_by_jobs"][:5],
                "top_cities_by_salary": data["top_cities_by_salary"][:5],
            }
            used_context = f"城市分析数据 (state={state or '全部'})"
        elif intent == "skills":
            job_level = filters.get("job_level") if filters else None
            data = get_skills_overview(job_level=job_level, limit=5)
            summary = {
                "top_skills": data["top_skills"][:5],
                "skill_salary_ranking": data["skill_salary_ranking"][:5],
            }
            used_context = f"技能分析数据 (job_level={job_level or '全部'})"
        elif intent == "dashboard":
            data = get_dashboard_summary()
            summary = {
                "kpi": data["kpi"],
                "top_3_cities": data["top_cities"][:3],
                "top_3_skills": data["top_skills"][:3],
            }
            used_context = "Dashboard 汇总数据"
        else:
            # general: 尝试给 dashboard 级摘要
            data = get_dashboard_summary()
            summary = {
                "kpi": data["kpi"],
                "top_3_cities": data["top_cities"][:3],
                "top_3_skills": data["top_skills"][:3],
            }
            used_context = "Dashboard 汇总数据（通用）"

        data_summary = json.dumps(summary, ensure_ascii=False, indent=2)
        template = _load_prompt_template("fact_qa")

        # 简单拼接最近 2 轮历史（如果提供）作为额外上下文提示
        history_text = ""
        if history and len(history) > 0:
            # 防御性过滤：只保留有效 user/assistant 对话，最多 4 条
            recent = [
                h for h in history[-8:]
                if h.get("role") in ("user", "assistant") and h.get("content", "").strip()
            ][-4:]
            if recent:
                history_text = "\n".join([f"{h['role']}: {h['content']}" for h in recent])
                history_text = f"以下是对话历史（供参考）：\n{history_text}\n\n"

        prompt = template.format(
            total_jobs=total_jobs,
            page_name=page,
            filters_text=_format_filters(filters),
            question=message,
            data_summary=data_summary,
        )
        full_user_prompt = history_text + prompt

        analysis = _kimi_chat_completion("你是一个专业的数据分析师。", full_user_prompt)
        return {
            "success": True,
            "message": "回答完成",
            "reply": analysis.strip(),
            "used_context": used_context,
        }
    except FileNotFoundError as e:
        return {"success": False, "message": _friendly_error_message(str(e)), "reply": "", "used_context": None}
    except ValueError as e:
        return {"success": False, "message": _friendly_error_message(str(e)), "reply": "", "used_context": None}
    except RuntimeError as e:
        return {"success": False, "message": _friendly_error_message(str(e)), "reply": "", "used_context": None}
    except Exception as e:
        return {"success": False, "message": _friendly_error_message(str(e)), "reply": "", "used_context": None}


def dashboard_summary(filters: Optional[Dict[str, Any]]) -> Dict[str, Any]:
    """生成 Dashboard AI 总结。"""
    try:
        total_jobs = _get_total_jobs()
        data = get_dashboard_summary()
        summary = {
            "kpi": data["kpi"],
            "job_level_distribution": data["job_level_distribution"],
            "top_5_cities": data["top_cities"][:5],
            "top_5_skills": data["top_skills"][:5],
            "salary_stats": data["salary_stats"],
        }
        data_summary = json.dumps(summary, ensure_ascii=False, indent=2)
        template = _load_prompt_template("dashboard_summary")
        prompt = template.format(
            total_jobs=total_jobs,
            data_summary=data_summary,
        )
        text = _kimi_chat_completion("你是一个专业的数据分析师。", prompt)
        return {
            "success": True,
            "message": "总结完成",
            "summary": text.strip(),
        }
    except FileNotFoundError as e:
        return {"success": False, "message": _friendly_error_message(str(e)), "summary": ""}
    except ValueError as e:
        return {"success": False, "message": _friendly_error_message(str(e)), "summary": ""}
    except RuntimeError as e:
        return {"success": False, "message": _friendly_error_message(str(e)), "summary": ""}
    except Exception as e:
        return {"success": False, "message": _friendly_error_message(str(e)), "summary": ""}


def ping_kimi() -> Dict[str, Any]:
    """
    最小鉴权测试：向 Kimi 发送一个极短请求，验证 key 是否可用。
    """
    try:
        client = _get_client()
        response = client.chat.completions.create(
            model=KIMI_MODEL,
            messages=[
                {"role": "user", "content": '请只回复两个字："连接成功"'},
            ],
            max_tokens=20,
            temperature=1.0,
        )
        content = response.choices[0].message.content or ""
        return {
            "success": True,
            "message": "Kimi API 连接正常",
            "response_preview": content.strip(),
        }
    except FileNotFoundError as e:
        return {"success": False, "message": _friendly_error_message(str(e)), "response_preview": ""}
    except ValueError as e:
        return {"success": False, "message": _friendly_error_message(str(e)), "response_preview": ""}
    except RuntimeError as e:
        return {"success": False, "message": _friendly_error_message(str(e)), "response_preview": ""}
    except Exception as e:
        return {"success": False, "message": _friendly_error_message(str(e)), "response_preview": ""}
