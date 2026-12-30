"""Private Study — Four-Classic Deep Read Runner (uses REMOTE Moonshot API).

NOTE ON DATA GOVERNANCE:
  - This repository permits a private GitHub backup remote after privacy audit
    (never a public repository, and never living private individuals' data in Git).
  - Running this script TRANSMITS the identity-stripped Stage 1 structural JSON
    to `https://api.moonshot.ai/v1`; for non-public persons, obtain explicit consent
    covering remote API processing before running.
  - Every run creates a NEW immutable SHA-256 sealed folder inside `studies/sealed/`
    (gitignored) — previous studies are never overwritten.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import pathlib
import re
import sys

STUDY_ROOT = pathlib.Path(__file__).resolve().parent.parent
if str(STUDY_ROOT) not in sys.path:
    sys.path.insert(0, str(STUDY_ROOT))

import study_env  # noqa: E402, F401
from resolver import resolve_chart  # noqa: E402
from seal_study import create_blind_seal  # noqa: E402

BASE_URL = "https://api.moonshot.ai/v1"
MODEL = "kimi-k3.1-pro"
SEALED_ROOT = STUDY_ROOT / "studies" / "sealed"

SYSTEM_PROMPT = """You are a senior Classical Chinese BaZi (子平八字) scholar working inside a private, human-in-the-loop research study.
You are given ONLY identity-stripped deterministic Stage 1 Resolved Field Maps (natal map once, plus midyear 07-01 snapshots for 2026 and 2027).
Do NOT recompute or alter any pillar, hidden stem, void, combination, clash, harm, destruction, punishment, or escalation in the provided JSON. If you notice an internal inconsistency or missing data, report it separately rather than silently fixing it.
Where any item is `ESCALATED` or `UNDETERMINED`, lay out EVERY candidate cleanly without guessing one as settled.

Perform a rigorous, honest **Four-Classic Comparative Study** in clear English with exact Classical Chinese terms beside every technical point (and clearly distinguish 原文 vs. paraphrase vs. unverified memory recollection — never fabricate a verbatim quote if uncertain):

1. **Observed Structural Map (Layer 1 Summary)**
   - Four (or Three, if hour unknown) Pillars (`四柱`), Day Master (`日主`), hidden stems (`藏干`), Natal Void (`空亡` — note-only vs. schools that weigh void), and natal vs. transit-activated relations.
   - List every open `ESCALATED` item (`E-21`, `E-23-scope`, `special_formation_gate`, etc.).

2. **《窮通寶鑑》 Lens — Climate & Exact Stem Prescription (`調候`)**
   - Give the classical Day-Stem × Birth-Month prescription (mark clearly if memory-based rather than scan-verified).
   - Check each named stem against actual visible stems, hidden stems, roots, and blockers — separating Day Master self from other visible stems.
   - Note whether the active `大運` and midyear 2026 / 2027 snapshots supply or withhold those stems.

3. **《子平真詮》 Lens — Formation, `順用`/`逆用`, `相神`, and `成敗救應`**
   - Month Command (`月令`), `格局` proposal, `順用` vs. `逆用` (`偏印` / `陽刃` / `建祿月劫` nuances if relevant), candidate `相神`, and `成格/敗格/救應/帶忌`.
   - Address `special_formation_gate` (`化格`/`從格`/`專旺格`) explicitly.

4. **《滴天髓》 Lens — `旺衰`, Rooting (`根氣`), Flow (`流通`), and Bridge (`通關`)**
   - Weigh Month Command pressure against actual branch roots, `印` support, `比劫` peers, and any active `三合`/`三會` frame.
   - Trace qi flow (`流通`) top row vs. bottom row and identify bridges (`通關`).

5. **《神峰通考》 Lens — Structural Disease & Medicine (`病藥說`)**
   - Name the clearest structural bottleneck(s) (`病`) and candidate medicine(s) (`藥`), noting where 《神峰通考》 adds nuance beyond the other three classics.

6. **Active Terrain: Current Decade (`大運`), 2026 Midyear (`丙午`), and 2027 Midyear (`丁未`)**
   - Separate natal holdings from what the decade and each annual pillar add (explicitly note that these are 07-01 midyear snapshots, not full 立春-to-立春 transition sweeps).
   - Lay out every `ESCALATED` interaction with all candidates side by side.
   - Zero fatalistic event claims, zero medical diagnoses/mortality predictions, zero financial/legal verdicts. Keep free will intact.

7. **Where a Public Autonomous Card (`v2`) Necessarily Simplifies This Read**
   - Highlight 2–4 nuances belonging in the Private Study rather than an unsupervised public card.
"""


def get_api_key() -> str:
    key = os.environ.get("MOONSHOT_API_KEY")
    if key:
        return key.strip()
    if sys.platform == "win32":
        import winreg

        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Environment") as reg:
            val, _ = winreg.QueryValueEx(reg, "MOONSHOT_API_KEY")
            if val:
                return str(val).strip()
    raise SystemExit("MOONSHOT_API_KEY not found in environment or HKCU\\Environment.")


def _strip_common(fm: dict, *, include_natal_pillars: bool) -> dict:
    keep_keys = (
        "day_master", "void", "formation",
        "branch_combinations", "branch_combination_failures", "half_frames", "branch_tokens",
        "stem_combinations", "stem_tokens",
        "clashes", "harms", "destructions", "punishments",
        "eliminations", "omissions", "escalations", "worlds",
    )
    out = {k: fm[k] for k in keep_keys if k in fm}
    pillars = fm.get("pillars") or {}
    if include_natal_pillars:
        out["pillars"] = {k: v for k, v in pillars.items() if k.startswith("natal.")}
    if "annual" in pillars:
        out["annual_pillar"] = pillars["annual"]
    if "decade" in pillars:
        out["decade_pillar"] = pillars["decade"]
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


def strip_identity(fm: dict) -> dict:
    """Single-map identity-stripped extractor (preserves annual & decade pillars; omits chart_id & raw input)."""
    return _strip_common(fm, include_natal_pillars=True)


def assert_no_identity_leaks(obj: object, forbidden_substrings: list[str], path: str = "$") -> None:
    """Recursively token-guard a payload against forbidden string/numeric identity tokens."""
    if isinstance(obj, dict):
        for k, v in obj.items():
            assert_no_identity_leaks(k, forbidden_substrings, f"{path}.<key:{k}>")
            assert_no_identity_leaks(v, forbidden_substrings, f"{path}.{k}")
    elif isinstance(obj, (list, tuple)):
        for i, item in enumerate(obj):
            assert_no_identity_leaks(item, forbidden_substrings, f"{path}[{i}]")
    elif isinstance(obj, (str, int, float)) and not isinstance(obj, bool):
        text = str(obj)
        for secret in forbidden_substrings:
            if not secret:
                continue
            pattern = (
                rf"\b{re.escape(secret)}\b"
                if re.fullmatch(r"[A-Za-z]+", secret) and len(secret) <= 6
                else re.escape(secret)
            )
            if re.search(pattern, text, re.IGNORECASE):
                raise ValueError(f"Identity leak detected at {path}: matched forbidden token")


def build_payload(birth: dt.datetime, city: str, sex: str, hour_known: bool) -> dict:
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
    payload = {
        "hour_known": hour_known,
        "natal_map": _strip_common(natal, include_natal_pillars=True),
        "active_2026_midyear_07_01": _strip_common(t2026, include_natal_pillars=False),
        "active_2027_midyear_07_01": _strip_common(t2027, include_natal_pillars=False),
    }
    forbidden = [birth.date().isoformat(), str(birth.year), city, "male", "female"]
    assert_no_identity_leaks(payload, forbidden)
    return payload


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--input-file", type=pathlib.Path, required=True, help="Local JSON with birth, city, sex, hour_known, blindness_mode")
    args = p.parse_args()

    cfg = json.loads(args.input_file.read_text(encoding="utf-8"))
    birth = dt.datetime.fromisoformat(cfg["birth"])
    city = str(cfg["city"])
    sex = str(cfg["sex"])
    hour_known = bool(cfg.get("hour_known", True))
    blindness_mode = str(cfg.get("blindness_mode", "sealed_identity_known_retrospective"))
    outcome_cutoff = str(cfg.get("outcome_cutoff", ""))

    payload = build_payload(birth, city, sex, hour_known=hour_known)
    user_text = "Identity-stripped Stage 1 Resolved Field Maps:\n\n" + json.dumps(payload, ensure_ascii=False, indent=2)

    from openai import OpenAI

    client = OpenAI(api_key=get_api_key(), base_url=BASE_URL, timeout=600.0, max_retries=0)
    print(f"Streaming private Four-Classic deep read to REMOTE API {MODEL} ({len(user_text):,} chars)...", flush=True)
    stream = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_text},
        ],
        stream=True,
        stream_options={"include_usage": True},
    )

    text_parts: list[str] = []
    finish_reason = None
    pt = ct = tt = r_chars = t_chars = last_report = 0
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

    if finish_reason != "stop":
        raise RuntimeError(f"Incomplete model stream (finish_reason={finish_reason!r}); refusing to seal as complete.")

    provenance = {
        **study_env.engine_provenance(),
        "model": MODEL,
        "remote_api": BASE_URL,
        "finish_reason": finish_reason,
        "prompt_tokens": pt,
        "completion_tokens": ct,
        "total_tokens": tt,
    }
    seal_info = create_blind_seal(
        SEALED_ROOT,
        preregistration={"blindness_mode": blindness_mode, "hour_known": hour_known, "outcome_cutoff": outcome_cutoff},
        analysis_input=payload,
        prompt_text=SYSTEM_PROMPT + "\n\n---\n\n" + user_text,
        blind_read_md="".join(text_parts),
        provenance=provenance,
        blindness_mode=blindness_mode,
        outcome_cutoff=outcome_cutoff,
    )
    print("Sealed study:", json.dumps(seal_info, indent=2))


if __name__ == "__main__":
    main()
