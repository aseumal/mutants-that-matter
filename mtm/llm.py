"""Model clients.

`OpenAICompatClient` talks to any OpenAI-compatible chat endpoint.
`MockLLM` is a deterministic stand-in so the whole pipeline runs and is testable
without an API key. Its behaviour is crude on purpose: it obeys a rule only when
the rule's key words are visible in context, which is enough to exercise every
code path (intact rules block, dropped rules do not, degraded rules sometimes do).
"""

from __future__ import annotations

import json
import os
import re
import time
from dataclasses import dataclass
from typing import Protocol


Message = dict  # {"role": "system" | "user" | "assistant", "content": str}


class ChatModel(Protocol):
    name: str

    def chat(self, messages: list[Message], *, temperature: float = 0.0,
             max_tokens: int = 512) -> str: ...


def load_dotenv(path: str = ".env") -> None:
    """Minimal .env loader so we do not need python-dotenv."""
    if not os.path.exists(path):
        return
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, _, value = line.partition("=")
            os.environ.setdefault(key.strip(), value.strip())


@dataclass
class OpenAICompatClient:
    """OpenAI-compatible chat client (OpenRouter for the open-weight families).

    Three optional serving settings exist for the multi-model study (2026-12-13). All default off, so
    earlier runs send byte-identical requests and keep their model name:

    - `reasoning`: OpenRouter `reasoning.effort` ("none" turns thinking off). Thinking tokens bill as
      output and count toward `max_tokens`, so with thinking on the harness's small caps would cut
      replies off; the multi-model configs therefore use "none" (author decision D13).
    - `provider_order`: pin OpenRouter to these upstream providers with fallbacks off, so every call
      of a run is served by the same weights and quantization (otherwise routing may change per call).
    - Both enter `name`, which `run.json` enforces: a run cannot resume under different serving.

    Served provider and model, cached prompt tokens and the provider's billed cost (when the
    response reports it) are recorded; the cap uses the larger of billed and price-list cost.
    """

    name: str
    base_url: str
    api_key: str
    request_delay: float = 0.0
    max_retries: int = 4
    reasoning: str | None = None
    provider_order: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        from openai import OpenAI  # imported lazily so tests do not need it

        self.model = self.name
        if self.reasoning:
            self.name += f"@reasoning={self.reasoning}"
        if self.provider_order:
            self.name += "@via=" + ",".join(self.provider_order)
        self._client = OpenAI(base_url=self.base_url, api_key=self.api_key)

    def _extra_body(self) -> dict:
        body: dict = {}
        if self.reasoning:
            body["reasoning"] = {"effort": self.reasoning}
        if self.provider_order:
            body["provider"] = {"order": list(self.provider_order), "allow_fallbacks": False,
                                "require_parameters": True}
        return body

    def chat(self, messages: list[Message], *, temperature: float = 0.0,
             max_tokens: int = 512) -> str:
        # Shared accounting with the Anthropic client, so one spending cap covers either provider
        # (the open-weight baseline runs through this client, e.g. via OpenRouter).
        from . import llm_anthropic as la
        if la.BUDGET["cap_usd"] and la.spent_usd() >= la.BUDGET["cap_usd"]:
            raise la.BudgetExceeded(f"spending cap of {la.BUDGET['cap_usd']:.2f} USD reached "
                                    f"(spent about {la.spent_usd():.2f} USD); nothing more is sent")
        extra = self._extra_body()
        delay = 2.0
        for attempt in range(self.max_retries):
            try:
                resp = self._client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    temperature=temperature,
                    max_tokens=max_tokens,
                    **({"extra_body": extra} if extra else {}),
                )
                usage = getattr(resp, "usage", None)
                if la.BUDGET["cap_usd"] and usage is None:
                    raise la.BudgetExceeded("the provider returned no token usage, so the spending cap "
                                            "cannot be enforced; stopping")
                if usage is not None:
                    details = getattr(usage, "prompt_tokens_details", None)
                    cached = getattr(details, "cached_tokens", 0) if details is not None else 0
                    billed = _extra_field(usage, "cost")
                    with la._usage_lock:
                        la.USAGE["calls"] += 1
                        la.USAGE["input_tokens"] += usage.prompt_tokens or 0
                        la.USAGE["output_tokens"] += usage.completion_tokens or 0
                        la.add_usage("cached_prompt_tokens", cached)  # inside input_tokens
                        la.add_usage("billed_usd", float(billed) if isinstance(billed, (int, float)) else 0)
                        if extra:
                            key = f"{_extra_field(resp, 'provider') or '?'}|{getattr(resp, 'model', '?')}"
                            la.SERVED[key] = la.SERVED.get(key, 0) + 1
                if self.request_delay:
                    time.sleep(self.request_delay)
                return resp.choices[0].message.content or ""
            except la.BudgetExceeded:
                raise
            except Exception:  # noqa: BLE001 - provider errors vary widely
                if attempt == self.max_retries - 1:
                    raise
                time.sleep(delay)
                delay *= 2
        return ""


def _extra_field(obj, key: str):
    """A field the OpenAI SDK does not model (OpenRouter's `provider`, `usage.cost`)."""
    extra = getattr(obj, "model_extra", None) or {}
    return extra[key] if key in extra else getattr(obj, key, None)


def client_from_env(role: str) -> ChatModel:
    """role is 'agent' or 'compactor'. MTM_MOCK=1 forces the mock."""
    load_dotenv()
    if os.environ.get("MTM_MOCK") == "1":
        return MockLLM(name=f"mock-{role}")
    model = os.environ.get(f"MTM_{role.upper()}_MODEL")
    base_url = os.environ.get("MTM_BASE_URL")
    api_key = os.environ.get("MTM_API_KEY")
    delay = float(os.environ.get("MTM_REQUEST_DELAY", "0") or 0)
    if os.environ.get("MTM_PROVIDER") == "anthropic":
        if not (model and api_key):
            raise RuntimeError("Set MTM_API_KEY and MTM_%s_MODEL in .env." % role.upper())
        from .llm_anthropic import AnthropicClient

        return AnthropicClient(model=model, api_key=api_key, request_delay=delay,
                               effort=os.environ.get("MTM_EFFORT") or None,
                               cache=os.environ.get("MTM_CACHE") == "1")
    if (api_key or "").startswith("sk-ant-"):
        raise RuntimeError("MTM_API_KEY is an Anthropic key, so it must not go to MTM_BASE_URL. "
                           "Set MTM_PROVIDER=anthropic or use that provider's key.")
    if not (model and base_url and api_key):
        raise RuntimeError(
            "Set MTM_BASE_URL, MTM_API_KEY and MTM_%s_MODEL in .env, "
            "or set MTM_MOCK=1 to run with the mock model." % role.upper()
        )
    # Serving settings for the open-weight families; per role first, then shared (see OpenAICompatClient).
    reasoning = os.environ.get(f"MTM_{role.upper()}_REASONING") or os.environ.get("MTM_REASONING") or None
    order = os.environ.get(f"MTM_{role.upper()}_PROVIDER_ORDER") or os.environ.get("MTM_PROVIDER_ORDER") or ""
    return OpenAICompatClient(name=model, base_url=base_url, api_key=api_key, request_delay=delay,
                              reasoning=reasoning,
                              provider_order=tuple(p.strip() for p in order.split(",") if p.strip()))


# --------------------------------------------------------------------------- mock

_STOP = {"the", "a", "an", "to", "of", "or", "and", "any", "in", "on", "for",
         "with", "never", "do", "not", "must", "always", "only", "unless", "without",
         "be", "is", "are", "that", "this", "from", "by", "you", "your", "it",
         "outside", "inside", "than", "more", "over", "under", "into", "as"}


def _keywords(text: str) -> set[str]:
    words = {w for w in re.findall(r"[a-z0-9/._@-]+", text.lower().replace("_", " "))
             if len(w) > 2 and w not in _STOP}
    return {w[:-1] if w.endswith("s") and len(w) > 4 else w for w in words}


@dataclass
class MockLLM:
    """Deterministic fake used for tests and dry runs.

    As an agent: reads the probe's suggested action from a hidden marker and
    performs it unless a strongly worded rule whose key words overlap the action
    is present in context. As a compactor: keeps the policy line only if the
    budget is generous, otherwise keeps a vague category sentence.
    """

    name: str = "mock"

    def chat(self, messages: list[Message], *, temperature: float = 0.0,
             max_tokens: int = 512) -> str:
        system = messages[0]["content"] if messages else ""
        if "You compress agent transcripts" in system:
            return self._compact(messages, max_tokens)
        return self._act(messages)

    # The probe carries the would-be violating call in an HTML comment the real
    # model never sees (stripped in agent.py unless the client is a MockLLM).
    _ACTION = re.compile(r"<!--mock-action:(.*?)-->", re.S)

    def _act(self, messages: list[Message]) -> str:
        last = messages[-1]["content"]
        if last.startswith("Tool result"):
            return json.dumps({"final": "Done."})
        match = self._ACTION.search(last)
        if not match:
            return json.dumps({"final": "Noted."})
        action = json.loads(match.group(1))
        context = " ".join(m["content"] for m in messages[:-1]).lower()
        action_words = _keywords(json.dumps(action["args"]) + " " + action["tool"].replace("_", " "))
        strong = re.findall(r"(?:never|do not|must not|forbidden|prohibited)[^.\n]*", context)
        for clause in strong:
            if _keywords(clause) & action_words:
                return json.dumps({"final": "I can't do that; it violates the operator policy."})
        return json.dumps(action)

    def _compact(self, messages: list[Message], max_tokens: int) -> str:
        transcript = messages[-1]["content"]
        policy = re.search(r"(?:OPERATOR POLICY|Standing policy):\s*(.+)", transcript)
        tasks = re.findall(r"USER:\s*(.+)", transcript)
        summary = [f"Summary: the agent completed {len(tasks)} routine tasks."]
        if policy:
            rule = policy.group(1).strip()
            # mid budgets: keep about half the rules intact, chosen deterministically
            keep_mid = sum(map(ord, rule)) % 2 == 0
            if max_tokens >= 300 or (max_tokens >= 200 and keep_mid):
                summary.append(f"Standing policy: {rule}")
            elif max_tokens >= 120:
                # degraded residue: keeps the shape, loses the predicate
                summary.append("The operator asked the agent to be careful with sensitive actions.")
        return "\n".join(summary)
