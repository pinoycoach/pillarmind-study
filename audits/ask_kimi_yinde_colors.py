"""Single-shot, read-only Kimi 3.1 Pro review of `pillarmind-yinde` color/direction correspondences."""
from __future__ import annotations

import os
import pathlib
import winreg

from openai import OpenAI

OUT_FILE = pathlib.Path(__file__).resolve().parent / "kimi_yinde_correspondence_review.md"
BASE_URL = "https://api.moonshot.ai/v1"
MODEL = "kimi-k3.1-pro"

SYSTEM_PROMPT = """You are a senior Classical Chinese BaZi (子平八字) scholar auditing `pillarmind-yinde`'s Five-Element correspondence selection (colors, directions, 河圖 numbers).
Answer strictly, clearly, and concisely in plain English with exact Classical Chinese terms beside technical points. Never invent verbatim quotations if uncertain; distinguish verified doctrine from editorial convention."""

USER_PROMPT = """Examine this exact discrepancy on an identity-free 4-pillar chart:

- Four Pillars (`四柱`): [SYNTHETIC TEST CHART] 戊寅 (Year) · 戊午 (Month) · 辛未 (Day) · 癸巳 (Hour)
- Day Master (`日主`): 辛 (Yin Metal) born in 午 (mid-summer Fire)
- Current `pillarmind-yinde` output (Step F rule F1, `review_flag=true`):
  - Strength score: -1.0 (`weak`)
  - Primary element (`用神`): **Earth (`土`, `己` 偏印, path `化` / `殺印相生`)** -> Center 中 · yellow/ochre · 5 and 10
  - Secondary element (`相神`): **Metal (`金`, `比肩`)** -> West 西 · white/metallic · 4 and 9
  - Note: `yinde/climate.py` currently only has 2 rows (both `甲` wood), so `調候` lookup returned `None` (unverified), and `choose()` only lets `調候` govern in balanced/F5 charts anyway.
- Earlier conversation with Kimi recommended:
  - **North (`北`, Water `水` — black, indigo, deep navy · 1 and 6)** + **West (`西`, Metal `金` — white, metallic · 4 and 9)**

Correspondence table used by `pillarmind-yinde`:
- Water (`水`): black, indigo, deep navy | north `北` | 1 and 6
- Wood (`木`): greens, teal | east `東` | 3 and 8
- Fire (`火`): red, vermilion | south `南` | 2 and 7
- Metal (`金`): white, metallic | west `西` | 4 and 9
- Earth (`土`): yellow, ochre | center `中` | 5 and 10

Answer these 4 focused questions concisely:
1. **Why did the two recommendations disagree?** (Center/Yellow `土` + West/White `金` vs. North/Black-Dark-Blue `水` + West/White `金` — explain the exact classical split: `扶抑 / 殺印相生` vs. `窮通寶鑑 調候` vs. dry Earth blocking `癸` Water.)
2. **Which pairing is classically stronger for `辛` Metal in `午` month (`戊寅 · 戊午 · 辛未 · 癸巳`) — or should both `調候` (Water/North) and `扶抑` (Earth/Center + Metal/West) be shown transparently, each labeled by its school?**
3. **Architectural recommendation for `pillarmind-yinde`:** How should `yinde` handle `調候` vs. `扶抑` on extreme Summer (`巳午未`) and Winter (`亥子丑`) charts? Should `調候` ever override `F1`–`F4`, or should `yinde` output separate named slots (`扶抑用神` vs. `調候用神`) instead of one single `"remedy"` row?
4. **Honesty note on colors/directions/numbers:** Briefly state how to present Five-Element color/direction/number correspondences faithfully (traditional symbolic correspondence, NOT medical or efficacy guarantee, and explicitly citing which school selected the element).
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


def main() -> None:
    client = OpenAI(api_key=get_api_key(), base_url=BASE_URL, timeout=600.0, max_retries=0)
    print(f"Streaming Yinde correspondence review to {MODEL}...", flush=True)
    stream = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": USER_PROMPT},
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
        f"<!-- KIMI YINDE CORRESPONDENCE REVIEW | model: {MODEL} | finish_reason: {finish_reason} | "
        f"prompt_tokens: {pt} | completion_tokens: {ct} | total_tokens: {tt} -->\n\n"
    )
    OUT_FILE.write_text(header + "".join(text_parts), encoding="utf-8")
    print(f"Done -> {OUT_FILE}")
    print(f"finish_reason={finish_reason} | prompt={pt} | completion={ct} | total={tt}")


if __name__ == "__main__":
    main()
