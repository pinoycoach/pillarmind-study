"""Private Study — Four-Classic Deep Read Runner (local only, never pushed).

Uses `study_env` to import the public repo's deterministic `resolver` read-only.
Strips personal identity (name, birth date, city, raw input record) before calling
`kimi-k3.1-pro` (single-shot, zero tools, streaming). Writes output strictly to
a gitignored `*_private_*.md` path inside `pillarmind-study/studies/`.

Usage (Windows PowerShell):
    python experiments/classical_deep_read.py "1969-07-05 09:32" "Manila" "male"
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import pathlib
import sys
import winreg

from openai import OpenAI

STUDY_ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(STUDY_ROOT))

import study_env  # noqa: E402, F401
from resolver import resolve_chart  # noqa: E402
from resolver.projection import project_v1  # noqa: E402

BASE_URL = "https://api.moonshot.ai/v1"
MODEL = "kimi-k3.1-pro"
OUT_FILE = STUDY_ROOT / "studies" / "_private_deep_read_latest.md"

SYSTEM_PROMPT = """You are a senior Classical Chinese BaZi (子平八字) scholar working inside a private, human-in-the-loop research study.
You are given ONLY identity-stripped deterministic Stage 1 Resolved Field Maps (natal, 2026 annual + active decade, and 2027 annual + active decade).
Do NOT recompute or contradict any pillar, hidden stem, void, combination, clash, harm, destruction, punishment, or escalation in the provided JSON.
Where any item is `ESCALATED` or `UNDETERMINED`, lay out EVERY candidate cleanly without guessing one as settled.

Perform a rigorous, honest **Four-Classic Comparative Study** in clear English with exact Classical Chinese terms beside every technical point (and clearly distinguish 原文 vs. later commentary vs. uncertain recollection — never fabricate a verbatim quote if uncertain):

1. **Observed Structural Map (Layer 1 Summary)**
   - Four Pillars (`四柱`), Day Master (`日主`), hidden stems (`藏干`), Natal Void (`空亡` — explicitly distinguishing note-only vs. schools that weigh void), and the key natal vs. transit-activated relations.
   - Note every open `ESCALATED` item (`E-21`, `E-23-scope`, `special_formation_gate`, etc.).

2. **《窮通寶鑑》 Lens — Climate & Exact Stem Prescription (`調候`)**
   - Give the classical Day-Stem × Birth-Month prescription (mark clearly if citing from memory vs. exact verified text).
   - Check each named stem against this chart's actual visible stems, hidden stems, roots, and blockers — distinguishing `透干` (visible) from hidden/absent.
   - Evaluate whether the active `大運` and 2026 / 2027 `流年` supply or withhold those exact stems.

3. **《子平真詮》 Lens — Formation, `順用`/`逆用`, `相神`, and `成敗救應`**
   - Examine Month Command (`月令`), `格局` proposal, `順用` vs. `逆用` (plus `偏印` / `陽刃` / `建祿月劫` nuances if relevant).
   - Identify candidate `相神` and assess `成格` / `敗格` / `救應` / `帶忌` under both the natal chart and the active `大運` + 2026 / 2027 `流年` (per ch. 26 `成格/變格` & ch. 28 `透清`).
   - Address `special_formation_gate` (`化格`/`從格`/`專旺格`) explicitly rather than assuming absence.

4. **《滴天髓》 Lens — `旺衰`, Rooting (`根氣`), Flow (`流通`), and Bridge (`通關`)**
   - Critically examine borderline strength questions (e.g., where a simple numeric score flags `weak`, weigh Month Command pressure against actual branch roots, `印` support, `比劫` peers, and any transit `三合`/`三會` frame).
   - Trace qi flow (`流通`) top row vs. bottom row and identify where conflict or excess stalls and what bridges it (`通關`).

5. **《神峰通考》 Lens — Structural Disease & Medicine (`病藥說`)**
   - Name the chart's clearest structural bottleneck(s) (`病`) and candidate medicine(s) (`藥`), explicitly flagging where 《神峰通考》 diverges from or adds nuance beyond the other three classics.

6. **Active Terrain: Current Decade (`大運`), 2026 (`丙午`), and 2027 (`丁未`)**
   - Separate what the natal chart already holds from what the decade and each annual pillar add.
   - Lay out every `ESCALATED` interaction with all candidates side by side.
   - Note honest structural-load areas (classic elemental load observations only — zero fatalistic event claims, zero medical diagnoses or mortality predictions, zero financial/legal verdicts). Keep human agency and free will intact throughout.

7. **Where the Public Autonomous Mirror (`v2`) Differs From This Deep Read**
   - Concisely highlight 2–4 nuances this Four-Classic study sees that a short unsupervised public card necessarily simplifies or leaves open (so the researcher can see what belongs in the Private Study vs. what could safely be promoted later).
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


def strip_identity(fm: dict) -> dict:
    """Remove birth date, time, city, zone, sex, raw input notes, and palaces beyond technical data."""
    keep_keys = (
        "day_master", "pillars", "void", "formation",
        "branch_combinations", "branch_combination_failures", "half_frames", "branch_tokens",
        "stem_combinations", "stem_tokens",
        "clashes", "harms", "destructions", "punishments",
        "eliminations", "omissions", "escalations", "worlds",
    )
    out = {k: fm[k] for k in keep_keys if k in fm}
    if "decade" in fm and isinstance(fm["decade"], dict):
        inf = fm["decade"].get("in_force") or {}
        out["decade"] = {
            "pillar": inf.get("pillar"),
            "index": inf.get("index"),
            "start_age": inf.get("start_age"),
            "token": inf.get("token"),
            "candidates": inf.get("candidates"),
        }
    return out


def build_payload(birth: dt.datetime, city: str, sex: str, hour_known: bool) -> str:
    natal = resolve_chart(birth, city, sex, hour_known=hour_known)
    t2026 = resolve_chart(
        birth, city, sex,
        as_of=dt.datetime(2026, 7, 1, 12, 0),
        layers=("decade", "annual"),
        hour_known=hour_known,
    )
    t2027 = resolve_chart(
        birth, city, sex,
        as_of=dt.datetime(2027, 7, 1, 12, 0),
        layers=("decade", "annual"),
        hour_known=hour_known,
    )
    bundle = {
        "hour_known": hour_known,
        "chart_id": project_v1(natal)["chart_id"],
        "natal_map": strip_identity(natal),
        "active_2026_map": strip_identity(t2026),
        "active_2027_map": strip_identity(t2027),
    }
    return json.dumps(bundle, ensure_ascii=False, indent=2)


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("birth", help="ISO birth datetime or date, e.g. '1969-07-05 09:32'")
    p.add_argument("city", help="Birth city, e.g. 'Manila'")
    p.add_argument("sex", choices=("male", "female"))
    p.add_argument("--hour-unknown", action="store_true")
    p.add_argument("--out", type=pathlib.Path, default=OUT_FILE)
    args = p.parse_args()

    birth = dt.datetime.fromisoformat(args.birth)
    body = build_payload(birth, args.city, args.sex, hour_known=not args.hour_unknown)

    client = OpenAI(api_key=get_api_key(), base_url=BASE_URL, timeout=600.0, max_retries=0)
    print(f"Streaming private Four-Classic deep read to {MODEL} ({len(body):,} chars)...", flush=True)
    stream = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": "Identity-stripped Stage 1 Resolved Field Maps:\n\n" + body},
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
        f"<!-- PRIVATE FOUR-CLASSIC DEEP STUDY | model: {MODEL} | finish_reason: {finish_reason} | "
        f"prompt_tokens: {pt} | completion_tokens: {ct} | total_tokens: {tt} -->\n\n"
    )
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(header + "".join(text_parts), encoding="utf-8")
    if reasoning_parts:
        args.out.with_suffix(".reasoning.md").write_text("".join(reasoning_parts), encoding="utf-8")
    print(f"Done -> {args.out}")
    print(f"finish_reason={finish_reason} | prompt={pt} | completion={ct} | total={tt}")


if __name__ == "__main__":
    main()
