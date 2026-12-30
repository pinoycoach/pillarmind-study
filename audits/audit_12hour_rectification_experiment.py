"""Single-shot, identity-stripped Kimi 3.1 Pro review of 12-hour (時辰) birth-hour rectification feasibility.

Reads the 13 JSON charts from the uploaded zip, strips ALL identifying fields
(no name, no birth date, no city, no timezone), computes deterministic `yinde`
outputs for each of the 12 double-hours, and asks `kimi-k3.1-pro` whether
12-hour discrimination + calibrated classifier scoring (Jev / gemini-decision-1)
is classically and methodologically defensible.
"""
from __future__ import annotations

import json
import os
import pathlib
import sys
import winreg
import zipfile

from openai import OpenAI

ZIP_PATH = pathlib.Path(
    os.environ.get("PILLARMIND_RECTIFICATION_ZIP", "")
)
YINDE_ROOT = pathlib.Path(
    os.environ.get("PILLARMIND_YINDE_REPO", str(pathlib.Path(__file__).resolve().parent.parent.parent / "pillarmind-yinde"))
)
OUT_FILE = pathlib.Path(__file__).resolve().parent / "kimi_12hour_rectification_review.md"
BASE_URL = "https://api.moonshot.ai/v1"
MODEL = "kimi-k3.1-pro"

sys.path.insert(0, str(YINDE_ROOT))
import yinde  # noqa: E402

ORDER = ["zi", "chou", "yin", "mao", "chen", "si", "wu", "wei", "shen", "you", "xu", "hai"]
WINDOW_MAP = {
    "zi": "23:00-01:00",
    "chou": "01:00-03:00",
    "yin": "03:00-05:00",
    "mao": "05:00-07:00",
    "chen": "07:00-09:00",
    "si": "09:00-11:00",
    "wu": "11:00-13:00",
    "wei": "13:00-15:00",
    "shen": "15:00-17:00",
    "you": "17:00-19:00",
    "xu": "19:00-21:00",
    "hai": "21:00-23:00",
}

SYSTEM_PROMPT = """You are a senior Classical Chinese BaZi (子平八字) scholar, statistical methodologist, and research-integrity auditor.
You are given an **identity-stripped** three-pillar natal chart (`戊午年 · 丁巳月 · 癸巳日`, female) plus deterministic resolver and `yinde` outputs across all **12 possible two-hour birth pillars (`子` through `亥`)** and the `hour_unknown` baseline.

Notice that ALL identifying metadata (name, exact birth date, birthplace, timezone) has been stripped. Do NOT attempt to guess who this person is.

Answer these four questions rigorously, concisely, and honestly:

1. **Classical & Methodological Feasibility of 12-Hour (`推時辰`) Discrimination Here:**
   - Is discriminating among the 12 two-hour pillars genuinely feasible on this `戊午 · 丁巳 · 癸巳` chart? Or do too many hours collapse into near-identical strength/formation/`用神` outcomes?
   - Note explicitly the **two-layer tension**: resolver proposes `正官格` across 9 of 12 hours while `yinde` scores **all 12 hours as `weak`** (`-3.0` to `-7.0`, Step D `not fired`), and `F1/F3` picks `metal` (`庚`/`辛`) across all 12!
   - Also flag the **special-formation gate** (`從財`/`從官`/`從勢` vs. `假從` vs. ordinary `正官格`), especially on the zero-root/zero-support Fire-Earth hours (`丁巳`, `戊午`, `己未`, `甲寅`, `乙卯`, `丙辰`), and explain why `yinde`'s Step D gate did not fire.
   - Flag the **early/late `子時` (夜子時 vs. 早子時)** and **true solar time vs. local clock time** caveats (without guessing any location).

2. **True Structural Clusters Across the 12 Hours (Four Classics):**
   - Group the 12 double-hours into genuinely distinct classical structural clusters across 《子平真詮》, 《窮通寶鑑》, 《滴天髓》, and 《神峰通考》.
   - Specifically address the structural singularities:
     - `壬子` (`沖 子午`, `丁壬`/`戊癸`, Water root)
     - `癸丑` (wet Earth vault `丑`, hidden `辛`/`癸`/`己`, `E-1@戊癸`)
     - `甲寅` / `乙卯` (Wood output hours — `傷官見官` / `食神制官`?)
     - `丙辰` (`正財格` proposed, wet Earth vault `辰`, hidden `癸`)
     - `丁巳` / `戊午` (Fire/Earth saturation — `從勢/從財/從官` hypothesis vs. weak ordinary `正官格`)
     - `己未` (`三會 巳午未` N25 escalation, `七殺` visible — `官殺混雜`?)
     - `庚申` (`六合 巳申`, `N25` two secondary stems visible, strong Metal-Water root, `刑 寅巳申` dormant? / `巳申`合化水?)
     - `辛酉` (`偏印` pure Metal root)
     - `壬戌` (dry Earth/Fire vault `戌`, `丁壬`/`戊癸`)
     - `癸亥` (`沖 巳亥` clashing month+day branches!, strong Water root, `E-1@戊癸`)
   - Note what 《窮通寶鑑》 says about `癸` Day Master in `巳` month (*note: mark clearly as memory-based, not scan-verified*).

3. **Can Calibrated Binary Classifiers (`jev-1.16.0` / `gemini-decision-1`) Legitimately Score the 12 Hours Against Public-Record Milestones?**
   - Distinguish sharply between:
     - What a calibrated binary/choice decision model **CAN** legitimately do (e.g., check consistency against pre-registered, falsifiable structural hypotheses, detect contradictions, prevent free-form prose drift / Barnum wording).
     - What it **CANNOT** do (prove a true birth hour, calculate a valid Bayesian posterior without calibrated base rates/priors, or eliminate hindsight/multiple-testing overfitting across 12 hypotheses × N events!).
   - Explain the **multiple-comparisons / Barnum trap** when fitting 12 hours to public biography.

4. **Minimum Honest Experimental Protocol for Phase 2 (Private Study Lab):**
   - If the founder still runs Phase 2 purely as a **private research experiment**, specify the exact minimum protocol:
     - Pre-register and **SHA-256 seal** the discriminating structural signatures & explicit **falsifiers** for each cluster *before* inspecting public-record events.
     - Use an honest label (`exploratory_hour_rectification_hypothesis` — **never** a confirmed birth hour).
     - Cap output at **cluster elimination / "least contradicted" hypotheses**, never a single claimed true hour, and include a random/null-baseline comparison and ordinary non-BaZi explanations.
     - Explicitly note what **must never** be promoted to the public website or presented as fact.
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


def _pillar_summary(p: dict) -> dict:
    return {
        "pillar": f"{p['stem']}{p['branch']}",
        "stem_ten_god": p.get("stem_ten_god"),
        "hidden_stems": [f"{h['stem']}({h['ten_god']})" for h in p.get("hidden_stems", [])],
        "void": p.get("void"),
    }


def _strip_and_summarize() -> dict:
    with zipfile.ZipFile(ZIP_PATH) as zf:
        by_key = {}
        unknown_raw = None
        for name in zf.namelist():
            if not name.endswith(".json"):
                continue
            fname = name.split("/")[-1]
            data = json.loads(zf.read(name))
            if fname == "chart_hour_unknown.json":
                unknown_raw = data
            else:
                key = fname.split("_")[1]
                by_key[key] = data

    natal_three = {
        role: _pillar_summary(unknown_raw["pillars"][role])
        for role in ("natal.year", "natal.month", "natal.day")
    }
    decade_info = unknown_raw.get("decade")
    unknown_summary = {
        "day_master": unknown_raw.get("day_master"),
        "sex": "female",
        "void": unknown_raw.get("void"),
        "formation_proposed": unknown_raw.get("formation", {}).get("proposed"),
        "formation_special_gate": unknown_raw.get("formation", {}).get("special_formation_gate"),
        "decade_metadata": decade_info,
        "natal_branch_combinations": list(unknown_raw.get("branch_combinations", {}).keys()),
        "natal_half_frames": unknown_raw.get("half_frames"),
        "natal_clashes": list(unknown_raw.get("clashes", {}).keys()),
        "natal_stem_combinations": {
            k: v.get("status") for k, v in unknown_raw.get("stem_combinations", {}).items()
        },
        "escalations": list(unknown_raw.get("escalations", {}).keys()),
    }

    hours_table = []
    for k in ORDER:
        d = by_key[k]
        yp = {
            p.split(".")[1]: d["pillars"][p]["stem"] + d["pillars"][p]["branch"]
            for p in ("natal.year", "natal.month", "natal.day", "natal.hour")
        }
        yh = {
            d["pillars"][p]["branch"]: [x["stem"] for x in d["pillars"][p]["hidden_stems"]]
            for p in ("natal.year", "natal.month", "natal.day", "natal.hour")
        }
        disp, tr, audit = yinde.run({"schema": "pillarmind.resolver/v1", "pillars": yp, "hidden_stems": yh})
        row = {
            "hour_branch_key": k,
            "local_window_generic": WINDOW_MAP[k],
            "hour_pillar": _pillar_summary(d["pillars"]["natal.hour"]),
            "resolver_formation_proposed": d.get("formation", {}).get("proposed"),
            "resolver_clashes": d.get("clashes"),
            "resolver_branch_combinations": d.get("branch_combinations"),
            "resolver_half_frames": d.get("half_frames"),
            "resolver_harms": d.get("harms"),
            "resolver_destructions": d.get("destructions"),
            "resolver_punishments": d.get("punishments"),
            "resolver_eliminations": d.get("eliminations"),
            "resolver_omissions": d.get("omissions"),
            "resolver_stem_combinations_active": {
                ck: cv for ck, cv in d.get("stem_combinations", {}).items() if cv.get("status") != "NOT_FIRING"
            },
            "resolver_escalations": list(d.get("escalations", {}).keys()),
            "yinde": {
                "strength_step_c": tr["steps"]["C"],
                "follower_step_d": tr["steps"]["D"],
                "tiaohou_step_e": tr["steps"]["E"],
                "choice_step_f": tr["steps"]["F"],
                "yongshen": disp.get("yongshen"),
                "xiangshen": disp.get("xiangshen"),
                "unfavorable": disp.get("unfavorable"),
                "school": disp.get("school"),
                "review_flag": disp.get("review_flag"),
                "review_reasons": tr.get("review_reasons"),
            },
        }
        hours_table.append(row)

    bundle_obj = {
        "anonymous_natal_three_pillars": natal_three,
        "hour_unknown_baseline": unknown_summary,
        "twelve_double_hours": hours_table,
    }
    raw_text = json.dumps(bundle_obj, ensure_ascii=False, indent=2)
    # Hard leak check: ensure no identifying strings slipped through.
    for forbidden in ("1978", "05-31", "May 31", "Davao", "Manila", "Sara", "Duterte", "Philippines"):
        if forbidden.lower() in raw_text.lower():
            raise ValueError(f"Identity leak detected in Kimi prompt bundle: {forbidden!r}")
    return bundle_obj


def main() -> None:
    bundle_obj = _strip_and_summarize()
    body = json.dumps(bundle_obj, ensure_ascii=False, indent=2)
    client = OpenAI(api_key=get_api_key(), base_url=BASE_URL, timeout=600.0, max_retries=0)
    print(f"Streaming 12-hour rectification review to {MODEL} ({len(body):,} chars)...", flush=True)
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
        f"<!-- KIMI AUDIT: 12-HOUR RECTIFICATION FEASIBILITY (IDENTITY-STRIPPED) | model: {MODEL} | "
        f"finish_reason: {finish_reason} | prompt_tokens: {pt} | completion_tokens: {ct} | total_tokens: {tt} -->\n\n"
    )
    OUT_FILE.write_text(header + "".join(text_parts), encoding="utf-8")
    print(f"Done -> {OUT_FILE}")
    print(f"finish_reason={finish_reason} | prompt={pt} | completion={ct} | total={tt}")


if __name__ == "__main__":
    main()
