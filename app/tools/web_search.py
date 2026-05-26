"""Web search tool abstraction.

Provides a simulated search interface. In production, integrate with
a real search API (SerpAPI, Bing, etc.) or use a domestic Chinese service.
"""

from __future__ import annotations
from typing import Optional
import json


def web_search(query: str, num_results: int = 5) -> list[dict]:
    """Search the web for information.

    Currently uses LLM to simulate search results based on training data.
    In production, replace with actual search API integration.

    Args:
        query: Search query string
        num_results: Number of results to return

    Returns:
        List of search result dicts with 'title', 'snippet', 'url' keys
    """
    from app.core.llm import chat_str

    prompt = f"""你是一个搜索引擎。用户搜索: "{query}"

请返回{num_results}条相关的搜索结果，以JSON数组格式返回，每个元素包含:
{{
    "title": "结果标题",
    "snippet": "结果摘要（50-100字）",
    "url": "结果URL"
}}

只输出JSON，不要其他内容。"""

    try:
        response = chat_str(messages=[{"role": "user", "content": prompt}], temperature=0.3)
        import re
        json_match = re.search(r'\[.*\]', response, re.DOTALL)
        if json_match:
            results = json.loads(json_match.group())
        else:
            results = json.loads(response)
        return results[:num_results]
    except Exception:
        return [
            {"title": f"关于 {query} 的搜索结果", "snippet": f"与'{query}'相关的信息汇总", "url": "#"}
        ]


def format_search_results(results: list[dict]) -> str:
    """Format search results as readable text."""
    if not results:
        return "未找到相关搜索结果。"
    lines = ["## 搜索结果\n"]
    for i, r in enumerate(results, 1):
        lines.append(f"### {i}. {r.get('title', '无标题')}")
        lines.append(f"{r.get('snippet', '无摘要')}")
        lines.append(f"来源: {r.get('url', '#')}\n")
    return "\n".join(lines)
