"""Single-shot, read-only Kimi 3.1 Pro audit of the `pillarmind-study` private lab."""
from __future__ import annotations

import os
import pathlib
import winreg

from openai import OpenAI

STUDY_ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT_FILE = pathlib.Path(__file__).resolve().parent / "kimi_audit_pillarmind_study.md"
BASE_URL = "https://api.moonshot.ai/v1"
MODEL = "kimi-k3.1-pro"

SYSTEM_PROMPT = """You are a senior Classical Chinese BaZi (子平八字) scholar, research-integrity auditor, and Python code reviewer.
You are auditing `pillarmind-study` — the founder's **Da Vinci Private Study** (local-only, zero Git remotes, human-in-the-loop).

CHARTER OF `pillarmind-study`:
- This is NOT the autonomous public website. It is a private research notebook where the founder performs **blind reads**, asks deeper questions where the charts genuinely allow understanding, and tests classical hypotheses across 《子平真詮》, 《窮通寶鑑》, 《滴天髓闡微》, and 《神峰通考》.
- Every private study is **sealed and SHA-256 hashed** locally before outcomes are inspected (so hindsight cannot rewrite a blind read).
- Nothing leaves the private study unless a vetted piece is intentionally promoted — either as deterministic, tested rules for the public engine, OR as carefully bounded **book excerpts** on public figures (sharing ONLY what relates to their public life, never private life, never casting moral judgment on the person, and explaining structurally why public-record moments *may* have resonated with the terrain without claiming causation).

Audit the actual files provided below rigorously and concisely:
1. **Code & Classical Logic Audit** (`study_env.py`, `tiaohou_table.py`, `dual_slot_yinde.py`, `classical_deep_read.py`):
   - Find every concrete bug, classical edge case, schema limitation, or privacy leak risk (even inside a local lab).
2. **120-Row 《窮通寶鑑》 Verification Schema**:
   - Before populating all 120 `(day_stem, month_branch)` rows, what exact fields and edition-verification standard must `TiaohouEntry` carry so it stays classically faithful (e.g., ordered stems vs. fallback branches/conditions vs. blocking/prohibiting stems like `無丁出干者`, `先…後…`, `透/藏`, edition/chapter/URL/scan hash)?
   - Call out any classical nuance missing from the current 3 verified + 5 candidate entries (including `甲/申`, `甲/戌`, `辛/午`, `丁/子`, `辛/寅`, `己/午`, `丙/卯`).
3. **Sealing & SHA-256 Hashing Protocol**:
   - Evaluate the founder's seal-and-hash design. Give a minimal, rock-solid local sealing protocol (what goes in the sealed manifest, separating *pre-outcome blind read* hash from *post-outcome public-record comparison*, and avoiding accidental identity leaks if a hash or excerpt is later shared).
4. **Public-Figure Book Excerpt Standard (e.g., Jensen Huang)**:
   - Evaluate the boundary: *"share only parts relevant to his public life, nothing more or less, never cast judgment on the person, explain why things may have happened."*
   - Give concrete editorial rules so the book reads like disciplined historical/structural inquiry rather than hindsight confirmation or veiled judgment.
5. **Prioritized Action List (Before Populating the 120 Rows & Running Jensen Huang's Deep Study)**.
"""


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
    rel_paths = [
        "README.md",
        "study_env.py",
        "experiments/tiaohou_table.py",
        "experiments/dual_slot_yinde.py",
        "experiments/classical_deep_read.py",
    ]
    parts = []
    for rel in rel_paths:
        text = (STUDY_ROOT / rel).read_text(encoding="utf-8")
        parts.append(f"\n\n===== FILE: {rel} =====\n\n{text}")
    return "".join(parts)


def main() -> None:
    body = build_bundle()
    client = OpenAI(api_key=get_api_key(), base_url=BASE_URL, timeout=600.0, max_retries=0)
    print(f"Streaming pillarmind-study audit to {MODEL} ({len(body):,} chars)...", flush=True)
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
    pt = ct = tt = r_chars = t_chars = last_report = 0
    finish_reason = None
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
        rc = getattr(choice.delta, "reasoning_content", None)
        if rc:
            r_chars += len(rc)
        if choice.delta.content:
            text_parts.append(choice.delta.content)
            t_chars += len(choice.delta.content)
        if r_chars + t_chars - last_report >= 2000:
            last_report = r_chars + t_chars
            print(f"  progress: reasoning={r_chars:,} chars | content={t_chars:,} chars", flush=True)

    header = (
        f"<!-- KIMI AUDIT: PILLARMIND-STUDY | model: {MODEL} | finish_reason: {finish_reason} | "
        f"prompt_tokens: {pt} | completion_tokens: {ct} | total_tokens: {tt} -->\n\n"
    )
    OUT_FILE.write_text(header + "".join(text_parts), encoding="utf-8")
    print(f"Done -> {OUT_FILE}")
    print(f"finish_reason={finish_reason} | prompt={pt} | completion={ct} | total={tt}")


if __name__ == "__main__":
    main()
