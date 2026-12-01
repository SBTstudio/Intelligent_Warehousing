"""DeepSeek 搜索接口测试。"""

from __future__ import annotations

import pytest

from app.llm import web_search


class _FakeResponse:
    def __init__(self, status_code=200, payload=None, text=""):
        self.status_code = status_code
        self._payload = payload or {}
        self.text = text

    def json(self):
        return self._payload


def test_deepseek_search_parses_results(monkeypatch):
    captured = {}

    def fake_post(url, **kwargs):
        captured["url"] = url
        captured["json"] = kwargs.get("json")
        return _FakeResponse(
            200,
            {
                "results": [
                    {
                        "title": "某零食品牌联名",
                        "url": "https://example.com/news",
                        "snippet": "联名礼盒上市",
                        "summary": "品牌推出联名礼盒",
                        "date": "2026-12-01",
                        "site_name": "示例新闻",
                    }
                ]
            },
        )

    monkeypatch.setattr(web_search.requests, "post", fake_post)
    items = web_search.deepseek_search(
        "零食 联名", "sk-test", "https://api.deepseek.com/v1", count=5
    )
    assert captured["url"] == "https://api.deepseek.com/v1/tools/search"
    assert captured["json"]["query"] == "零食 联名"
    assert captured["json"]["count"] == 5
    assert len(items) == 1
    assert items[0].title == "某零食品牌联名"
    context = web_search.format_search_context(items)
    assert "示例新闻" in context
    assert "https://example.com/news" in context


def test_deepseek_search_requires_key():
    with pytest.raises(web_search.WebSearchError):
        web_search.deepseek_search("测试", "")


def test_deepseek_search_rejects_non_deepseek_base():
    with pytest.raises(web_search.WebSearchError):
        web_search.deepseek_search("测试", "sk-test", "https://api.openai.com/v1")


def test_deepseek_search_handles_auth_error(monkeypatch):
    monkeypatch.setattr(
        web_search.requests, "post", lambda *args, **kwargs: _FakeResponse(401)
    )
    with pytest.raises(web_search.WebSearchError, match="鉴权"):
        web_search.deepseek_search("测试", "bad-key")


def test_deepseek_fetch_parses_page(monkeypatch):
    captured = {}

    def fake_post(url, **kwargs):
        captured["url"] = url
        captured["json"] = kwargs.get("json")
        return _FakeResponse(
            200,
            {"title": "联名新闻", "content": "# 正文\n某品牌推出联名礼盒。"},
        )

    monkeypatch.setattr(web_search.requests, "post", fake_post)
    page = web_search.deepseek_fetch(
        "https://example.com/news", "sk-test", "https://api.deepseek.com/v1"
    )
    assert captured["url"] == "https://api.deepseek.com/v1/tools/fetch"
    assert captured["json"]["url"] == "https://example.com/news"
    assert page.title == "联名新闻"
    assert "联名礼盒" in page.content
    context = web_search.format_fetch_context(page)
    assert "标题：联名新闻" in context
    assert "https://example.com/news" in context


def test_deepseek_fetch_rejects_invalid_url():
    with pytest.raises(web_search.WebSearchError):
        web_search.deepseek_fetch("file:///etc/passwd", "sk-test")
