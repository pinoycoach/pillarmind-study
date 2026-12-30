"""Single-shot, read-only Kimi 3.1 Pro final audit of Track B (yinde patch + registry coverage) and Track C (post-outcome seal + Jensen Huang book excerpt draft)."""
from __future__ import annotations

import json
import os
import pathlib
import subprocess
import sys
import winreg

from openai import OpenAI

STUDY_ROOT = pathlib.Path(__file__).resolve().parent.parent
YINDE_ROOT = pathlib.Path(
    os.environ.get("PILLARMIND_YINDE_REPO", str(STUDY_ROOT.parent / "pillarmind-yinde"))
)
OUT_FILE = pathlib.Path(__file__).resolve().parent / "kimi_audit_final_track_b_c.md"
BASE_URL = "https://api.moonshot.ai/v1"
MODEL = "kimi-k3.1-pro"

sys.path.insert(0, str(STUDY_ROOT / "experiments"))
import tiaohou_table  # noqa: E402

SYSTEM_PROMPT = """You are a senior Classical Chinese BaZi (子平八字) scholar, Python code reviewer, and research-integrity/editorial auditor.
Perform a concise, rigorous, read-only FINAL audit of four concrete artifacts bundled below:

1. **Track B1 — `pillarmind-yinde` Option A patch (`git diff origin/build-step2-2026-09-28..HEAD`)**:
   - Verify whether `follower_gate` properly keeps SP-13 (`for branch in hidden_stems:`) and spec `HONGFAN_ORDER` tie-breaking while fixing the dominance bug (4 beats 3 regardless of `HONGFAN_ORDER`).
   - Verify whether `choose.py` + `pipeline.py` accurately preserve the exact `F5-調候` stem (e.g., `丁` over earlier `丙` for `甲/酉`), and flag any remaining edge case (e.g., missing `hour` pillar, `tiaohou["pick"]` empty/multi-stem, or `audit` wording).
   - Check the regression tests in `tests/test_follower_and_tiaohou.py` for adequacy and determinism.
   - Note: `yinde/*.py` was re-vendored to `.claude/worktrees/energy-exchange` on local branch `fix/yinde-revendor-follower-tiaohou` (not pushed to `feat/energy-exchange` or `main`). Give a clear merge/hold verdict.

2. **Track B2 — `tiaohou_table.coverage_report()`**:
   - Verify honesty and safety of keeping 119 Wikisource rows as `secondary_transcribed`/`draft` (`engine_eligible == 0`) and `乙_丑` as `unsourced` (since no printed-edition scan exists on Archive.org/ctext/Wikisource). Confirm zero fabricated `scan_double_checked` claims.

3. **Track C1 — `post_outcome_comparison.md` (attached to `study-b8393d911108c3c4`)**:
   - Check adherence to the 4-state rubric (`supported comparison` / `ambiguous` / `contrary` / `not testable`).
   - Check whether hindsight bias, causal slippage, snapshot-scope overreach (`07-01` vs Nov–Dec), or dropped open escalations (`E-21`, `E-18-scope`, `E-23-scope`, `N25`, `N50`, `E-19`, `從財` vs `正財格`, `A1/U11` void, `刑寅巳申` omission) appear anywhere.

4. **Track C2 — `jensen_huang_book_excerpt_draft.md`**:
   - Audit strictly against all 12 editorial rules (birth-data provenance & `hour_known=False`, `sealed_identity_known_retrospective`, whitelisted public-life roles only, zero private/family/health/mortality/wealth/stock/motives/moral verdicts, all 5 evidentiary layers explicitly labeled, non-causal language, negative space + ordinary explanations, verification notice on the 4 links, no future predictions, editorial review gate).
   - Call out any specific sentence that needs tightening before publication.

5. **Overall Verdict & Next Gate**:
   - Pass / Pass-with-conditions / Fail for each artifact, plus the exact remaining human gates before pushing `fix/yinde-revendor-follower-tiaohou` or publishing any book excerpt.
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
    diff = subprocess.check_output(
        ["git", "-C", str(YINDE_ROOT), "diff", "origin/build-step2-2026-09-28..HEAD"],
        text=True,
        encoding="utf-8",
    )
    post_cmp = (
        STUDY_ROOT
        / "studies"
        / "sealed"
        / "study-b8393d911108c3c4"
        / "post_outcome"
        / "post_outcome_comparison.md"
    ).read_text(encoding="utf-8")
    excerpt = (STUDY_ROOT / "studies" / "jensen_huang_book_excerpt_draft.md").read_text(encoding="utf-8")
    cov = json.dumps(tiaohou_table.coverage_report(), ensure_ascii=False, indent=2)

    return (
        f"===== ARTIFACT 1: pillarmind-yinde git diff (origin/build-step2-2026-09-28..HEAD) =====\n\n{diff}\n\n"
        f"===== ARTIFACT 2: tiaohou_table.coverage_report() =====\n\n{cov}\n\n"
        f"===== ARTIFACT 3: study-b8393d911108c3c4/post_outcome/post_outcome_comparison.md =====\n\n{post_cmp}\n\n"
        f"===== ARTIFACT 4: studies/jensen_huang_book_excerpt_draft.md =====\n\n{excerpt}\n"
    )


def main() -> None:
    body = build_bundle()
    client = OpenAI(api_key=get_api_key(), base_url=BASE_URL, timeout=600.0, max_retries=0)
    print(f"Streaming final Track B+C audit to {MODEL} ({len(body):,} chars)...", flush=True)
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

    if finish_reason != "stop":
        raise RuntimeError(f"Incomplete stream finish_reason={finish_reason!r}")

    header = (
        f"<!-- KIMI AUDIT: FINAL TRACK B+C | model: {MODEL} | finish_reason: {finish_reason} | "
        f"prompt_tokens: {pt} | completion_tokens: {ct} | total_tokens: {tt} -->\n\n"
    )
    OUT_FILE.write_text(header + "".join(text_parts), encoding="utf-8")
    print(f"Done -> {OUT_FILE}")
    print(f"finish_reason={finish_reason} | prompt={pt} | completion={ct} | total={tt}")


if __name__ == "__main__":
    main()
