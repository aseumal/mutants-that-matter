"""Serving settings for the multi-model study (2026-12-13): off by default, pinned when set."""

from types import SimpleNamespace as NS

import pytest


def _usage(prompt=1000, completion=100, cost=None, cached=0):
    u = NS(prompt_tokens=prompt, completion_tokens=completion,
           prompt_tokens_details=NS(cached_tokens=cached))
    u.model_extra = {"cost": cost} if cost is not None else {}
    return u


def _client(monkeypatch, usage, **kw):
    pytest.importorskip("openai")
    from mtm import llm_anthropic as la
    from mtm.llm import OpenAICompatClient
    monkeypatch.setattr(la, "USAGE", {"calls": 0, "input_tokens": 0, "output_tokens": 0})
    monkeypatch.setattr(la, "SERVED", {})
    monkeypatch.setattr(la, "BUDGET", {"cap_usd": 1.0, "input_per_mtok": 1.0, "output_per_mtok": 1.0,
                                       "spent_before_usd": 0.0})
    c = OpenAICompatClient(name="qwen/q", base_url="http://localhost:9", api_key="x", max_retries=1, **kw)
    calls = []
    resp = NS(usage=usage, model="qwen/q-20260814", model_extra={"provider": "DeepInfra"},
              choices=[NS(message=NS(content="ok"))])

    def create(**kwargs):
        calls.append(kwargs)
        return resp
    c._client = NS(chat=NS(completions=NS(create=create)))
    return c, la, calls


def test_default_request_and_name_unchanged(monkeypatch):
    c, la, calls = _client(monkeypatch, _usage())
    assert c.chat([{"role": "user", "content": "hi"}]) == "ok"
    assert c.name == "qwen/q"
    assert "extra_body" not in calls[0] and calls[0]["model"] == "qwen/q"
    assert la.SERVED == {}
    assert set(la.USAGE) == {"calls", "input_tokens", "output_tokens"}   # no new keys when unused


def test_pinned_provider_and_reasoning(monkeypatch):
    c, la, calls = _client(monkeypatch, _usage(cached=400), reasoning="none",
                           provider_order=("deepinfra",))
    c.chat([{"role": "user", "content": "hi"}], max_tokens=50)
    body = calls[0]["extra_body"]
    assert body["reasoning"] == {"effort": "none"}
    assert body["provider"] == {"order": ["deepinfra"], "allow_fallbacks": False, "require_parameters": True}
    assert calls[0]["model"] == "qwen/q" and calls[0]["max_tokens"] == 50
    assert c.name == "qwen/q@reasoning=none@via=deepinfra"   # enforced by run.json
    assert la.SERVED == {"DeepInfra|qwen/q-20260814": 1}
    assert la.USAGE["cached_prompt_tokens"] == 400


def test_cap_uses_billed_cost_when_higher(monkeypatch):
    c, la, _ = _client(monkeypatch, _usage(prompt=10, completion=10, cost=2.5))
    c.chat([{"role": "user", "content": "hi"}])
    assert la.listed_cost(la.USAGE) < 0.001
    assert la.spent_usd() == pytest.approx(2.5)
    with pytest.raises(la.BudgetExceeded):
        c.chat([{"role": "user", "content": "hi"}])


def test_env_settings_per_role(monkeypatch, tmp_path):
    pytest.importorskip("openai")
    from mtm.llm import client_from_env
    monkeypatch.chdir(tmp_path)
    for k in ("MTM_MOCK", "MTM_REASONING", "MTM_PROVIDER_ORDER"):
        monkeypatch.delenv(k, raising=False)
    monkeypatch.setenv("MTM_PROVIDER", "openai")
    monkeypatch.setenv("MTM_BASE_URL", "https://openrouter.ai/api/v1")
    monkeypatch.setenv("MTM_API_KEY", "sk-or-x")
    monkeypatch.setenv("MTM_AGENT_MODEL", "qwen/q")
    monkeypatch.setenv("MTM_COMPACTOR_MODEL", "qwen/q")
    monkeypatch.setenv("MTM_REASONING", "none")
    monkeypatch.setenv("MTM_COMPACTOR_PROVIDER_ORDER", "deepinfra, parasail")
    assert client_from_env("agent").name == "qwen/q@reasoning=none"
    assert client_from_env("compactor").name == "qwen/q@reasoning=none@via=deepinfra,parasail"


def test_anthropic_cache_flag_and_cost(monkeypatch):
    pytest.importorskip("anthropic")
    from mtm import llm_anthropic as la
    from mtm.llm_anthropic import AnthropicClient
    monkeypatch.setattr(la, "USAGE", {"calls": 0, "input_tokens": 0, "output_tokens": 0})
    monkeypatch.setattr(la, "BUDGET", {"cap_usd": 10.0, "input_per_mtok": 1.0, "output_per_mtok": 5.0,
                                       "spent_before_usd": 0.0})
    sent = []
    reply = NS(content=[NS(type="text", text="ok")], stop_reason="end_turn",
               usage=NS(input_tokens=100, output_tokens=0, cache_read_input_tokens=1_000_000,
                        cache_creation_input_tokens=0))
    for cache in (False, True):
        c = AnthropicClient(model="claude-x", api_key="k", cache=cache)
        c._client = NS(messages=NS(create=lambda **kw: sent.append(kw) or reply))
        c.chat([{"role": "system", "content": "S"}, {"role": "user", "content": "U"}])
    assert sent[0]["system"] == "S"                       # off: unchanged request
    assert sent[1]["system"] == [{"type": "text", "text": "S", "cache_control": {"type": "ephemeral"}}]
    # two calls, each 1M cached tokens at 0.1x of 1 USD/MTok, plus 100 fresh input tokens
    assert la.spent_usd() == pytest.approx(2 * (0.1 + 100 / 1e6))
