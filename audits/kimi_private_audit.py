"""Read-only private Kimi audit runner (lives in Antigravity scratch, outside the repo)."""
import argparse
import os
import pathlib
import subprocess
import sys
import winreg

from openai import OpenAI

BASE_URL = "https://api.moonshot.ai/v1"
REPO = pathlib.Path(
    os.environ.get("PILLARMIND_KIMI_REPO", str(pathlib.Path(__file__).resolve().parent.parent.parent / "pillarmind-kimi"))
)
OUT_DIR = pathlib.Path(__file__).resolve().parent


def get_api_key() -> str:
    key = os.environ.get("MOONSHOT_API_KEY")
    if key:
        return key.strip()
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Environment") as reg:
            val, _ = winreg.QueryValueEx(reg, "MOONSHOT_API_KEY")
            if val:
                return str(val).strip()
    except OSError:
        pass
    sys.exit("MOONSHOT_API_KEY not found in environment or HKCU\\Environment.")


def make_client() -> OpenAI:
    return OpenAI(api_key=get_api_key(), base_url=BASE_URL, timeout=600.0, max_retries=0)


def list_models() -> None:
    c = make_client()
    models = sorted(m.id for m in c.models.list().data)
    for m in models:
        print(m)


def git_show(ref: str, path: str) -> str:
    res = subprocess.run(
        ["git", "-C", str(REPO), "show", f"{ref}:{path}"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if res.returncode != 0:
        return f"[UNAVAILABLE: {ref}:{path} -> {res.stderr.strip()}]"
    return res.stdout


def git_diff(spec: str, paths: list[str]) -> str:
    res = subprocess.run(
        ["git", "-C", str(REPO), "diff", spec, "--", *paths],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if res.returncode != 0:
        return f"[DIFF ERROR: {res.stderr.strip()}]"
    return res.stdout


def read_local(relpath: str) -> str:
    p = REPO / relpath
    if not p.exists():
        return f"[MISSING: {relpath}]"
    return p.read_text(encoding="utf-8", errors="replace")


def run_single_shot(model: str, system_prompt: str, user_content: str, out_file: pathlib.Path) -> None:
    c = make_client()
    print(f"Streaming single-shot read-only audit to {model} ({len(user_content):,} chars)...", flush=True)
    stream = c.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_content},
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

    text = "".join(text_parts)
    reasoning = "".join(reasoning_parts)
    header = (
        f"<!-- KIMI READ-ONLY AUDIT | model: {model} | finish_reason: {finish_reason} | "
        f"prompt_tokens: {pt} | completion_tokens: {ct} | total_tokens: {tt} -->\n\n"
    )
    out_file.write_text(header + text, encoding="utf-8")
    if reasoning:
        out_file.with_suffix(".reasoning.md").write_text(reasoning, encoding="utf-8")
    print(f"Done -> {out_file}")
    print(f"finish_reason={finish_reason} | prompt={pt} | completion={ct} | total={tt}")


def build_audit_1() -> tuple[str, str]:
    system_prompt = """You are a senior Classical Chinese BaZi (子平八字) scholar and technical auditor.
Your task is a STRICTLY READ-ONLY doctrinal audit against the repository's own classical source corpus and V10 ledger.
Do NOT invent external citations not grounded in classical texts; cite the exact Chinese classical原文 (子平真詮, 窮通寶鑑, 滴天髓闡微, 神峰通考, 三命通會) and exact sections/lines of the provided files.

Audit the **1–6 Reading Protocol & Public Autonomous Terrain Guide** (`public_terrain_guide.md`, `public_chart_and_terrain_guide.md`, and `classical_bazi_reading_protocol.md`) against:
1. `bazi_source_cited_study_corpus.md` (the repo's classical source-cited study corpus)
2. `stack/v10_0_1f_reconciliation_ledger.md` (the repo's V10 classical reconciliation ledger)

Answer in clear, structured English with exact Classical Chinese terms beside every technical point:
1. **Overall Verdict**: Does the 1–6 sequence (1. Climate 調候 → 2. Architecture 格局 → 3. Capacity 扶抑 → 4. Bridge/Medicine/Flow 通關/病藥/流通 → 5. Active Terrain 大運/流年 → 6. Closing/Bias Gate) faithfully align with how the five classical masters read charts?
2. **Step-by-Step Doctrinal Alignment (Steps 1–6)**: For each step, state:
   - What aligns well with the old Chinese texts (with exact 原文/principles).
   - Where it oversimplifies, inverts classical priority (e.g., 調候 vs 格局 vs 扶抑 precedence across 子平真詮 / 窮通寶鑑 / 滴天髓), or conflates distinct schools without noting the seam.
3. **Stage 2 Rubric & Tag Audit**: Check the fixed multiple-choice tags (Climate, Architecture, Day Master Capacity, Bridge Element, Active Year Terrain). Are any classical categories missing, misclassified, or doctrinally risky (e.g., 格局 vs 月令本氣透干, 從格/專旺, 病藥 vs 通關, 空亡)?
4. **English-First Translation Audit**: Check whether the plain-English translations of classical terms (`財`, `七殺`, `傷官`, `正印`, `調候`, `格局`, `相神`, `通關`, etc.) preserve classical meaning without commercial softening or distortion.
5. **Prioritized Recommendations**: Concise, actionable list of exact doctrinal corrections (ranked Critical / Important / Minor).
"""
    files = [
        ("origin/feat/energy-exchange:docs/public_terrain_guide.md", git_show("origin/feat/energy-exchange", "docs/public_terrain_guide.md")),
        ("experiments/out/public_chart_and_terrain_guide.md", read_local("experiments/out/public_chart_and_terrain_guide.md")),
        ("experiments/out/classical_bazi_reading_protocol.md", read_local("experiments/out/classical_bazi_reading_protocol.md")),
        ("bazi_source_cited_study_corpus.md", read_local("bazi_source_cited_study_corpus.md")),
        ("stack/v10_0_1f_reconciliation_ledger.md", read_local("stack/v10_0_1f_reconciliation_ledger.md")),
    ]
    body = "\n".join(f"\n\n===== FILE: {name} =====\n\n{content}" for name, content in files)
    return system_prompt, body


def build_audit_2() -> tuple[str, str, list[tuple[str, int]]]:
    system_prompt = """You are a senior Classical Chinese BaZi (子平八字) scholar and Python code auditor.
Your task is a STRICTLY READ-ONLY audit of the live public-facing PR (`origin/feat/energy-exchange`) — specifically `resolver/`, `yinde/`, `terrain.py`, `reading.py`, `service.py` — plus the unmerged resolver fix on `escalation-index-registration-2026-12-08`.

Audit the actual code against:
1. Classical Chinese BaZi texts (`子平真詮`, `窮通寶鑑`, `滴天髓`, `神峰通考`) and the repo's own `bazi_source_cited_study_corpus.md`.
2. The 1–6 Public Terrain Guide (`docs/public_terrain_guide.md`): **Does the code actually implement what the 1–6 guide claims?**

Be specific and cite exact file names, function names, and classical Chinese terms:
1. **Architecture Reality Check (Guide vs. Code)**: Where does `terrain.py` / `reading.py` / `yinde/` / `resolver/` match the 1–6 guide, and where does it diverge (e.g., Stage 2 classification vs. Stage 3 checker, what `yinde/` computes deterministically vs. what the LLM drafts, fallback behavior)?
2. **`yinde/` Classical Logic Audit** (`climate.py`, `strength.py`, `follower.py`, `stems.py`, `choose.py`, `guard.py`, `tables.py`, `tally.py`, `pipeline.py`):
   - Audit every classical formula, threshold, 調候 table, 扶抑/得令/得地/得勢 logic, 從格 (follower) criteria, 格局/透干 logic, and 病藥/通關 selection against classical Chinese texts.
   - Call out any bug, classical misinterpretation, or missing edge case!
3. **`resolver/` Audit (`derive.py`, `resolve.py`, `formation.py`, `rulings.py`, `tables.py`)**:
   - Check the classical interaction rules (三會, 三合, 六合, 五合, 沖, 刑, 害, 破, 空亡, 藏干, 月令/格局) and the `escalation-index-registration-2026-12-08` diff (N66) — is `origin/feat/energy-exchange` missing important fixes from `escalation-index-registration-2026-12-08`?
4. **`reading.py` & `terrain.py` Classical Fidelity Audit**:
   - Check the 《滴天髓》 verses and translations in `reading.py`, the Ten Gods & interaction descriptions, and `terrain.py`'s `build_terrain_brief()`, prompts, and `check_facts()` guardrails.
5. **Prioritized Findings Table (Critical / High / Medium / Low)** with exact file + function + classical basis + recommended fix.
"""
    ref = "origin/feat/energy-exchange"
    pr_paths = [
        "docs/public_terrain_guide.md",
        "terrain.py",
        "reading.py",
        "service.py",
        "resolver/tables.py",
        "resolver/rulings.py",
        "resolver/formation.py",
        "resolver/derive.py",
        "resolver/resolve.py",
        "yinde/tables.py",
        "yinde/climate.py",
        "yinde/strength.py",
        "yinde/follower.py",
        "yinde/stems.py",
        "yinde/tally.py",
        "yinde/choose.py",
        "yinde/guard.py",
        "yinde/pipeline.py",
    ]
    files = [(f"{ref}:{p}", git_show(ref, p)) for p in pr_paths]
    files.append((
        "DIFF: origin/feat/energy-exchange..HEAD (resolver/ only)",
        git_diff("origin/feat/energy-exchange..HEAD", ["resolver/"]),
    ))
    files.append(("bazi_source_cited_study_corpus.md", read_local("bazi_source_cited_study_corpus.md")))
    sizes = [(name, len(content)) for name, content in files]
    body = "\n".join(f"\n\n===== FILE: {name} =====\n\n{content}" for name, content in files)
    return system_prompt, body, sizes


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--list-models", action="store_true")
    p.add_argument("--audit", type=int, choices=[1, 2])
    p.add_argument("--model", default="")
    p.add_argument("--dry-run", action="store_true")
    args = p.parse_args()

    if args.list_models:
        list_models()
        return

    sizes: list[tuple[str, int]] = []
    if args.audit == 1:
        sys_p, body = build_audit_1()
        out = OUT_DIR / "kimi_audit_1_guide_vs_classics.md"
    elif args.audit == 2:
        sys_p, body, sizes = build_audit_2()
        out = OUT_DIR / "kimi_audit_2_pr_code_vs_classics.md"
    else:
        p.error("Pass --list-models or --audit {1,2}")

    if args.dry_run:
        for name, n in sizes:
            print(f"  {n:>8,}  {name}")
        print(f"Audit {args.audit}: system={len(sys_p):,} chars | body={len(body):,} chars (~{(len(sys_p)+len(body))//3:,} est tokens)")
        return

    if not args.model:
        p.error("--model is required when running an audit")
    run_single_shot(args.model, sys_p, body, out)


if __name__ == "__main__":
    main()
