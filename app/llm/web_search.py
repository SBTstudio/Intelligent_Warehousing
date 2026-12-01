"""DeepSeek 网页搜索接口。

DeepSeek 提供独立的 Search / Fetch API，和 Chat Completions 分开：
    POST https://api.deepseek.com/v1/tools/search
    POST https://api.deepseek.com/v1/tools/fetch

本模块只用 Search，把结果整理成适合喂给报告模型的文本。
"""

from __future__ import annotations

import os
from dataclasses import dataclass

import requests

DEEPSEEK_BASE = "https://api.deepseek.com"
SEARCH_PATH = "/v1/tools/search"


class WebSearchError(RuntimeError):
    """搜索失败。"""


@dataclass
class FetchedPage:
    title: str
    url: str
    content: str


@dataclass
class SearchItem:
    title: str
    url: str
    snippet: str
    summary: str
    date: str
    site_name: str


def _endpoint(base_url: str) -> str:
    base = (base_url or DEEPSEEK_BASE).strip().rstrip("/")
    if base.endswith("/chat/completions"):
        base = base[: -len("/chat/completions")]
    if base.endswith("/v1"):
        return f"{base}/tools/search"
    return f"{base}{SEARCH_PATH}"


def api_key_from_config(config, env: dict[str, str] | None = None) -> str:
    env = env or os.environ
    return (env.get("SMARTWMS_API_KEY") or getattr(config, "api_key", "") or "").strip()


def deepseek_fetch(
    url: str,
    api_key: str,
    base_url: str = DEEPSEEK_BASE,
    timeout: int = 60,
) -> FetchedPage:
    """抓取单个网页，返回标题与 Markdown 正文。"""
    target = str(url or "").strip()
    if not target.startswith(("http://", "https://")):
        raise WebSearchError("只支持 http/https 网页地址")
    if not api_key.strip():
        raise WebSearchError("未配置 DeepSeek API Key")
    if "deepseek.com" not in (base_url or "").lower():
        raise WebSearchError("当前 Base URL 不是 DeepSeek，无法使用 DeepSeek Fetch")

    base = (base_url or DEEPSEEK_BASE).strip().rstrip("/")
    if base.endswith("/chat/completions"):
        base = base[: -len("/chat/completions")]
    endpoint = f"{base}/tools/fetch" if base.endswith("/v1") else f"{base}/v1/tools/fetch"
    try:
        response = requests.post(
            endpoint,
            headers={
                "Authorization": f"Bearer {api_key.strip()}",
                "Content-Type": "application/json",
            },
            json={"url": target[:8192]},
            timeout=max(5, int(timeout)),
        )
    except requests.RequestException as exc:
        raise WebSearchError(f"连接 DeepSeek Fetch 失败：{exc}") from exc
    if response.status_code in (401, 403):
        raise WebSearchError("DeepSeek Fetch 鉴权失败，请检查 API Key")
    if response.status_code == 429:
        raise WebSearchError("DeepSeek Fetch 限流，请稍后重试")
    if response.status_code >= 400:
        raise WebSearchError(
            f"DeepSeek Fetch 返回 HTTP {response.status_code}：{(response.text or '')[:180]}"
        )
    try:
        data = response.json()
    except ValueError as exc:
        raise WebSearchError("DeepSeek Fetch 返回了非 JSON 响应") from exc
    if not isinstance(data, dict):
        raise WebSearchError("DeepSeek Fetch 返回结构不符合预期")
    return FetchedPage(
        title=str(data.get("title") or target),
        url=target,
        content=str(data.get("content") or ""),
    )


def format_fetch_context(page: FetchedPage, max_chars: int = 5000) -> str:
    content = " ".join(page.content.split())
    return (
        f"标题：{page.title}\n"
        f"链接：{page.url}\n"
        f"正文：{content[:max_chars]}"
    )


def deepseek_search(
    query: str,
    api_key: str,
    base_url: str = DEEPSEEK_BASE,
    count: int = 6,
    timeout: int = 20,
    need_content: bool = False,
) -> list[SearchItem]:
    """调用 DeepSeek Search API，返回结构化结果。"""
    text = str(query or "").strip()
    if not text:
        raise WebSearchError("搜索词不能为空")
    if not api_key.strip():
        raise WebSearchError("未配置 DeepSeek API Key")
    if "deepseek.com" not in (base_url or "").lower():
        raise WebSearchError("当前 Base URL 不是 DeepSeek，无法使用 DeepSeek Search")

    payload = {
        "query": text[:128],
        "count": max(1, min(20, int(count))),
        "need_content": bool(need_content),
    }
    try:
        response = requests.post(
            _endpoint(base_url),
            headers={
                "Authorization": f"Bearer {api_key.strip()}",
                "Content-Type": "application/json",
            },
            json=payload,
            timeout=max(5, int(timeout)),
        )
    except requests.RequestException as exc:
        raise WebSearchError(f"连接 DeepSeek Search 失败：{exc}") from exc

    if response.status_code in (401, 403):
        raise WebSearchError("DeepSeek Search 鉴权失败，请检查 API Key")
    if response.status_code == 429:
        raise WebSearchError("DeepSeek Search 限流，请稍后重试")
    if response.status_code >= 400:
        detail = (response.text or "")[:180]
        raise WebSearchError(f"DeepSeek Search 返回 HTTP {response.status_code}：{detail}")
    try:
        data = response.json()
    except ValueError as exc:
        raise WebSearchError("DeepSeek Search 返回了非 JSON 响应") from exc

    rows = data.get("results", []) if isinstance(data, dict) else []
    if not isinstance(rows, list):
        return []
    items: list[SearchItem] = []
    for row in rows:
        if not isinstance(row, dict):
            continue
        url = str(row.get("url") or "").strip()
        title = str(row.get("title") or "").strip()
        if not url and not title:
            continue
        items.append(
            SearchItem(
                title=title or url,
                url=url,
                snippet=str(row.get("snippet") or "").strip(),
                summary=str(row.get("summary") or "").strip(),
                date=str(row.get("date") or "").strip(),
                site_name=str(row.get("site_name") or "").strip(),
            )
        )
    return items


def format_search_context(items: list[SearchItem], max_items: int = 6, max_chars: int = 5000) -> str:
    """把搜索结果压成报告模型可读的文本，带来源 URL。"""
    lines = []
    for index, item in enumerate(items[: max(1, max_items)], start=1):
        body = item.summary or item.snippet or ""
        body = " ".join(body.split())
        lines.append(
            f"[{index}] {item.title}\n"
            f"来源：{item.site_name or item.url}\n"
            f"时间：{item.date or '未知'}\n"
            f"链接：{item.url}\n"
            f"摘要：{body[:500]}"
        )
    text = "\n\n".join(lines)
    return text[:max_chars]
