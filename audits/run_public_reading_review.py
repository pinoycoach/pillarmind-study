"""Audit 3: Single-shot, read-only Kimi 3.1 Pro review of actual public-facing readings."""
from __future__ import annotations

import datetime as dt
import json
import os
import pathlib
import sys
import winreg

from openai import OpenAI

PUBLIC_REPO = pathlib.Path(
    os.environ.get(
        "PILLARMIND_PUBLIC_REPO",
        str(pathlib.Path(__file__).resolve().parent.parent.parent / "pillarmind-kimi" / ".claude" / "worktrees" / "energy-exchange"),
    )
)
OUT_FILE = pathlib.Path(__file__).resolve().parent / "kimi_audit_3_public_readings.md"
BASE_URL = "https://api.moonshot.ai/v1"
MODEL = "kimi-k3.1-pro"

sys.path.insert(0, str(PUBLIC_REPO))
import reading  # noqa: E402
from resolver import resolve_chart  # noqa: E402


def get_api_key() -> str:
    key = os.environ.get("MOONSHOT_API_KEY")
    if key:
        return key.strip()
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Environment") as reg:
        val, _ = winreg.QueryValueEx(reg, "MOONSHOT_API_KEY")
        if val:
            return str(val).strip()
    raise SystemExit("MOONSHOT_API_KEY not found in environment or HKCU\\Environment.")


def build_bundle() -> str:
    taylor = (PUBLIC_REPO / "studies" / "public" / "taylor-swift.md").read_text(encoding="utf-8")
    jensen = (PUBLIC_REPO / "studies" / "public" / "jensen-huang.md").read_text(encoding="utf-8")
    trump = (PUBLIC_REPO / "studies" / "public" / "donald-trump.md").read_text(encoding="utf-8")

    # Deterministic reading.py fixed-sentence output (identity-free: no name, date, or city sent).
    sample_map = resolve_chart(dt.datetime(1945, 3, 28, 2, 20), "Maasin", None)
    fixed_reading = reading.compose(sample_map)
    fixed_json = json.dumps(fixed_reading, ensure_ascii=False, indent=2)

    parts = [
        ("PUBLISHED STUDY 1 (unknown-hour, homepage featured): studies/public/taylor-swift.md", taylor),
        ("PUBLISHED STUDY 2 (unknown-hour, with public-record timeline): studies/public/jensen-huang.md", jensen),
        ("PUBLISHED STUDY 3 (known-hour, 4-pillar): studies/public/donald-trump.md", trump),
        ("SAMPLE DETERMINISTIC FALLBACK READING (reading.compose output, identity-stripped)", fixed_json),
    ]
    return "\n".join(f"\n\n===== {title} =====\n\n{content}" for title, content in parts)


SYSTEM_PROMPT = """You are both a senior Classical Chinese BaZi (子平八字) scholar and an empathetic editor reviewing what an ordinary human visitor actually reads on a free, autonomous public website ("Time and Season").

IMPORTANT CONTEXT:
- This is the PUBLIC autonomous version. It has NO human reader watching, so it deliberately excludes health/medical, death/mortality, financial/money advice, legal verdicts, and fatalistic predictions.
- The founder wants a **two-room** separation: deep, nuanced, human-reviewed readings (including explicit-consent questions and V9/V10 structural-load research) live in a private study; the **public version** must be **genuinely helpful and classically honest — neither overpromising nor underpromising — while staying out of domains that require human touch and empathy.**

Evaluate the 4 actual public outputs provided (3 published studies + 1 deterministic `reading.py` fallback JSON):
1. **Overall Reader Experience & Classical Impression**: What does an ordinary visitor actually walk away with? What does a classical Chinese BaZi reader notice immediately?
2. **What Works Genuinely Well**: Specific strengths in clarity, warmth, humility, honesty about open items, and non-fatalism (quote exact phrases).
3. **What Is Lacking (Concrete Gaps & Inaccuracies)**:
   - Classical inaccuracies or oversimplifications visible right on the page (e.g., climate descriptions vs. actual month/pillars, `七殺格` / `格局` framing, generic `High-Friction` / `Consolidation & Rest` weather labels, `沖`/`刑`/`害`/`破`/`三會` explained accurately or not).
   - Reader-value gaps: where does the reading feel flat, mechanical, overly guarded, or leave the reader staring at terms without understanding *what the terrain feels like* or *how to navigate it responsibly* (without giving prescriptive commands)?
   - Specific critique of the `reading.py` fallback output vs. the published studies (notice tone, jargon, usefulness for a first-time visitor who gets the fallback).
   - Specific note on the Jensen Huang public-record timeline: does juxtaposing resignation/reinstatement/hearings with "High-Friction Weather" read cleanly and honestly, or does it risk inviting hindsight bias despite the disclaimer?
4. **Top 3–5 Concrete Improvements** (ranked by impact-to-risk ratio) that would make the front-facing public reading genuinely helpful and classically faithful — **without overpromising, without fabricating unknown birth hours, and without crossing into health, death, money, or legal verdicts**.
5. **What Should Stay in the Private Study** (explicitly name 2–3 things NOT to put on the autonomous public page).
"""


def main() -> None:
    body = build_bundle()
    client = OpenAI(api_key=get_api_key(), base_url=BASE_URL, timeout=600.0, max_retries=0)
    print(f"Streaming Audit 3 to {MODEL} ({len(body):,} chars)...", flush=True)
    stream = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": body},
        ],
        stream=True,
        stream_options={"include_usage": True},
    )
    text_parts: list[str] = []
    reasoning_parts: list[str] = []
    finish_reason = None
    pt = ct = tt = 0
    r_chars = t_chars = 0
    last_report = 0

    for chunk in stream:
        if getattr(chunk, "usage", None):
            pt = chunk.usage.prompt_tokens or pt
            ct = chunk.usage.completion_tokens or ct
            tt = chunk.usage.total_tokens or tt
        if not chunk.choices:
            continue
        choice = chunk.choices[0]
        if choice.finish_reason:
            finish_reason = choice.finish_reason
        delta = choice.delta
        rc = getattr(delta, "reasoning_content", None)
        if rc:
            reasoning_parts.append(rc)
            r_chars += len(rc)
        if delta.content:
            text_parts.append(delta.content)
            t_chars += len(delta.content)
        total_now = r_chars + t_chars
        if total_now - last_report >= 2000:
            last_report = total_now
            print(f"  progress: reasoning={r_chars:,} chars | content={t_chars:,} chars", flush=True)

    header = (
        f"<!-- KIMI READ-ONLY AUDIT 3 (PUBLIC READINGS) | model: {MODEL} | finish_reason: {finish_reason} | "
        f"prompt_tokens: {pt} | completion_tokens: {ct} | total_tokens: {tt} -->\n\n"
    )
    OUT_FILE.write_text(header + "".join(text_parts), encoding="utf-8")
    if reasoning_parts:
        OUT_FILE.with_suffix(".reasoning.md").write_text("".join(reasoning_parts), encoding="utf-8")
    print(f"Done -> {OUT_FILE}")
    print(f"finish_reason={finish_reason} | prompt={pt} | completion={ct} | total={tt}")


if __name__ == "__main__":
    main()
