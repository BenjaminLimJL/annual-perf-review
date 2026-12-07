"""Pluggable AI review step — works with any AI system.

Providers:
  openai  — any OpenAI-compatible Chat Completions API
            (OpenAI, Azure OpenAI, Ollama, Groq, vLLM, LM Studio, …)
  cmd     — any local CLI: prompt on stdin → JSON on stdout
  mock    — offline deterministic drafter (no network; for demo/desktop)

AI does the review writing from criteria + grabbed evidence.
Humans still own final calibration / sign-off.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import urllib.error
import urllib.request
from typing import Any


SYSTEM_PROMPT = """You are a performance-review writing assistant.
Given department criteria and grabbed evidence for one employee, draft the review.
Rules:
- Use only provided evidence. Do not invent facts, metrics, or links.
- If evidence is thin, say so briefly and keep claims cautious.
- Ratings are DRAFT suggestions only; mark them as draft pending calibration.
- Return ONLY valid JSON (no markdown fences) with this shape:
{
  "narrative": {
    "went_well": string,
    "opportunity_challenge": string,
    "what_good_looks_like_next": string,
    "key_accomplishments": [string, ...],
    "impact": string,
    "collaboration": string,
    "ownership_craft_values": string
  },
  "rating": {
    "overall": string,
    "goal_delivery": string,
    "behavior": string,
    "peer_summary": string,
    "manager_recommendation": string,
    "calibration_notes": string
  },
  "forward_plan": {
    "next_goals": string,
    "development_actions": string,
    "support_needed": string
  }
}
"""


def _extract_json(text: str) -> dict[str, Any]:
    text = text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*", "", text)
        text = re.sub(r"\s*```$", "", text)
    return json.loads(text)


def _merge_ai_into_review(review: dict[str, Any], ai: dict[str, Any], provider: str) -> dict[str, Any]:
    out = json.loads(json.dumps(review))  # deep copy via JSON
    if isinstance(ai.get("narrative"), dict):
        out.setdefault("narrative", {}).update({k: v for k, v in ai["narrative"].items() if v is not None})
    if isinstance(ai.get("rating"), dict):
        out.setdefault("rating", {}).update({k: v for k, v in ai["rating"].items() if v is not None})
    if isinstance(ai.get("forward_plan"), dict):
        # keep employee_comments untouched unless AI provided it
        for k, v in ai["forward_plan"].items():
            if v is not None:
                out.setdefault("forward_plan", {})[k] = v
    meta = out.setdefault("_meta", {})
    meta["ai_provider"] = provider
    meta["ai_draft"] = True
    meta["ai_note"] = "AI drafted narrative/rating/forward plan. Human calibration required."
    return out


def build_user_prompt(*, criteria: dict[str, Any], person: dict[str, Any], review: dict[str, Any]) -> str:
    payload = {
        "criteria": criteria,
        "grabbed_person": person,
        "skeleton_review": {
            "identity": review.get("identity"),
            "kpis": review.get("kpis"),
        },
    }
    return (
        "Draft the annual performance review from this input JSON.\n\n"
        + json.dumps(payload, indent=2)
    )


class OpenAICompatibleProvider:
    """Any server that implements POST /v1/chat/completions."""

    def __init__(self) -> None:
        self.base_url = os.environ.get("PERF_REVIEW_AI_BASE_URL", "https://api.openai.com/v1").rstrip("/")
        self.model = os.environ.get("PERF_REVIEW_AI_MODEL", "gpt-4o-mini")
        self.api_key = os.environ.get("PERF_REVIEW_AI_API_KEY") or os.environ.get("OPENAI_API_KEY", "")

    def complete(self, system: str, user: str) -> str:
        if not self.api_key and "localhost" not in self.base_url and "127.0.0.1" not in self.base_url:
            raise RuntimeError(
                "OpenAI-compatible provider needs PERF_REVIEW_AI_API_KEY (or OPENAI_API_KEY), "
                "or point PERF_REVIEW_AI_BASE_URL at a local server (Ollama/LM Studio)."
            )
        url = f"{self.base_url}/chat/completions"
        body = {
            "model": self.model,
            "temperature": 0.2,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
        }
        data = json.dumps(body).encode("utf-8")
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        req = urllib.request.Request(url, data=data, headers=headers, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=120) as resp:
                payload = json.loads(resp.read().decode("utf-8"))
        except urllib.error.URLError as exc:
            raise RuntimeError(f"AI HTTP call failed ({url}): {exc}") from exc
        try:
            return payload["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as exc:
            raise RuntimeError(f"Unexpected AI response shape: {payload}") from exc


class CmdProvider:
    """Any AI CLI: receives full prompt on stdin, prints JSON (or text containing JSON)."""

    def __init__(self) -> None:
        self.cmd = os.environ.get("PERF_REVIEW_AI_CMD", "")
        if not self.cmd:
            raise RuntimeError(
                "cmd provider requires PERF_REVIEW_AI_CMD, e.g. "
                "'ollama run llama3' or a wrapper script."
            )

    def complete(self, system: str, user: str) -> str:
        prompt = f"{system}\n\n{user}\n"
        result = subprocess.run(
            self.cmd,
            input=prompt,
            text=True,
            shell=True,
            capture_output=True,
            check=False,
        )
        if result.returncode != 0:
            raise RuntimeError(
                f"AI cmd failed ({self.cmd}): {result.stderr.strip() or result.stdout.strip()}"
            )
        return result.stdout


class MockProvider:
    """Offline stand-in so desktops without an LLM can still exercise the AI path."""

    def complete(self, system: str, user: str) -> str:
        data = json.loads(user.split("input JSON.\n\n", 1)[-1])
        person = data.get("grabbed_person", {})
        kpis = data.get("skeleton_review", {}).get("kpis", [])
        skills = person.get("skills", {}) or {}

        accomplishments: list[str] = []
        went = []
        opp = []
        for skill_data in skills.values():
            if skill_data.get("went_well"):
                went.append(skill_data["went_well"])
            if skill_data.get("opportunity"):
                opp.append(skill_data["opportunity"])
            accomplishments.extend(skill_data.get("accomplishments") or [])

        kpi_lines = "; ".join(
            f"{k.get('objective')}: {k.get('actual')} ({k.get('status')})" for k in kpis
        )
        name = person.get("name", "Employee")
        draft = {
            "narrative": {
                "went_well": " ".join(went)
                or f"{name} met core department skill expectations based on grabbed evidence.",
                "opportunity_challenge": " ".join(opp)
                or "Evidence for stretch growth is limited; define clearer stretch goals next period.",
                "what_good_looks_like_next": (
                    data.get("criteria", {}).get("skills", [{}])[0].get("what_good_looks_like")
                    or "Raise the bar on measurable outcomes tied to department skills."
                ),
                "key_accomplishments": accomplishments
                or [f"Delivered against: {kpi_lines}" if kpi_lines else "Complete evidence pack"],
                "impact": (
                    f"Based on grabbed KPIs ({kpi_lines}), contribution is visible in owned scope."
                    if kpi_lines
                    else "Impact needs stronger evidence links."
                ),
                "collaboration": (
                    "Collaborate across partners as needed to land skill outcomes; "
                    "seek broader influence where opportunity notes suggest."
                ),
                "ownership_craft_values": (
                    "Shows ownership of committed work. Continue tightening evidence quality for calibration."
                ),
            },
            "rating": {
                "overall": "3 — Meets Expectations (AI draft; pending calibration)",
                "goal_delivery": "3 (AI draft)",
                "behavior": "3 (AI draft)",
                "peer_summary": "No peer corpus in grabber payload; leave for manager input.",
                "manager_recommendation": "Retain — confirm in calibration",
                "calibration_notes": (
                    "Mock AI draft from grabbed evidence only. Replace with openai/cmd provider for real model."
                ),
            },
            "forward_plan": {
                "next_goals": "Convert opportunity areas into 2–3 measurable goals for next period.",
                "development_actions": "Pair with mentor/stretch assignment aligned to department skill.",
                "support_needed": "Manager support for time and clear success metrics.",
            },
        }
        return json.dumps(draft)


def resolve_provider(name: str | None = None):
    provider = (name or os.environ.get("PERF_REVIEW_AI_PROVIDER") or "mock").strip().lower()
    if provider in {"openai", "openai_compatible", "http"}:
        return "openai", OpenAICompatibleProvider()
    if provider == "cmd":
        return "cmd", CmdProvider()
    if provider == "mock":
        return "mock", MockProvider()
    raise ValueError(
        f"Unknown AI provider {provider!r}. Use: openai | cmd | mock "
        "(or set PERF_REVIEW_AI_PROVIDER)."
    )


def run_ai_review(
    *,
    criteria: dict[str, Any],
    person: dict[str, Any],
    review: dict[str, Any],
    provider_name: str | None = None,
) -> dict[str, Any]:
    pname, provider = resolve_provider(provider_name)
    user = build_user_prompt(criteria=criteria, person=person, review=review)
    raw = provider.complete(SYSTEM_PROMPT, user)
    ai = _extract_json(raw)
    return _merge_ai_into_review(review, ai, pname)
