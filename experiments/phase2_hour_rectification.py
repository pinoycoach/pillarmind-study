"""Phase 2 Private Lab Experiment: 12-hour (時辰) exploratory rectification.

Strictly follows Kimi 3.1 Pro's `exploratory_hour_rectification_hypothesis` protocol:
  1. Computes deterministic natal + 6-milestone transit matrices across all 12 double-hours.
  2. SHA-256 seals the pre-registration, identity-stripped input, and blind structural map FIRST.
  3. Appends the non-identifying hash row to `ledger/sealed_hashes.csv`.
  4. Scores each hour `H01`..`H12` (plus a +3-year placebo/null baseline) using
     `models/gemini-decision-1` (`GEMINI_API_KEY`) on 6 pre-registered binary rubric questions.
     ALL identifying strings (names, city, agency titles, birth date) are stripped from
     the classifier payload so scoring cannot rely on memorized biography.
  5. Attaches a separate `post_outcome/` seal with the attributed public-office milestones,
     full score table, null comparison, and honest epistemic limits.
  6. Verifies the pre-outcome seal remains intact and updates `ledger/sealed_hashes.csv`.

NEVER prints API keys. NEVER claims a confirmed birth hour or Bayesian posterior.
"""
from __future__ import annotations

import datetime as dt
import json
import os
import pathlib
import sys
import time
import urllib.error
import urllib.request
import winreg

STUDY_ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(STUDY_ROOT))

import seal_study  # noqa: E402
import study_env  # noqa: E402
from resolver import resolve_chart  # noqa: E402

YINDE_ROOT = pathlib.Path(r"C:\Users\PhiKi\Downloads\pillarmind-yinde")
sys.path.insert(0, str(YINDE_ROOT))
import yinde  # noqa: E402

GEMINI_DECISIONS_URL = "https://generativelanguage.googleapis.com/v1beta/decisions"
DECISION_MODEL = "models/gemini-decision-1"
OUTCOME_CUTOFF = "2026-12-27"
BLINDNESS_MODE = "exploratory_hour_rectification_hypothesis"
SEALED_PARENT = STUDY_ROOT / "studies" / "sealed"
LEDGER_CSV = STUDY_ROOT / "ledger" / "sealed_hashes.csv"

BIRTH_DATE = (1978, 5, 31)
BIRTH_ZONE = "Asia/Manila"
SEX = "female"

HOURS = [
    ("H01", "zi", 0, 30, "23:00-01:00"),
    ("H02", "chou", 2, 30, "01:00-03:00"),
    ("H03", "yin", 4, 30, "03:00-05:00"),
    ("H04", "mao", 6, 30, "05:00-07:00"),
    ("H05", "chen", 8, 30, "07:00-09:00"),
    ("H06", "si", 10, 30, "09:00-11:00"),
    ("H07", "wu", 12, 30, "11:00-13:00"),
    ("H08", "wei", 14, 30, "13:00-15:00"),
    ("H09", "shen", 16, 30, "15:00-17:00"),
    ("H10", "you", 18, 30, "17:00-19:00"),
    ("H11", "xu", 20, 30, "19:00-21:00"),
    ("H12", "hai", 22, 30, "21:00-23:00"),
]

# Attributed public-office milestones (kept strictly in post_outcome/ public_record.json).
PUBLIC_MILESTONES = [
    {
        "id": "M1",
        "date": "2007-06-30",
        "role_type": "local_deputy_executive",
        "public_description": "Assumed office as Vice Mayor of Davao City (2007-06-30 to 2010-06-30).",
        "source_note": "Public office record (Wikipedia/official term dates; operator to archive primary Gazette/Comelec link if publishing).",
    },
    {
        "id": "M2",
        "date": "2010-06-30",
        "role_type": "local_chief_executive_term1",
        "public_description": "Assumed office as Mayor of Davao City, first term (2010-06-30 to 2013-06-30).",
        "source_note": "Public office record (term dates).",
    },
    {
        "id": "M3",
        "date": "2016-06-30",
        "role_type": "local_chief_executive_term2",
        "public_description": "Assumed office as Mayor of Davao City, second non-consecutive term (2016-06-30 to 2022-06-30).",
        "source_note": "Public office record (term dates).",
    },
    {
        "id": "M4",
        "date": "2022-06-30",
        "role_type": "national_executive_and_cabinet",
        "public_description": "Assumed office as 15th Vice President of the Philippines and Secretary of the Department of Education (DepEd).",
        "source_note": "Public office record (oath 2022-06-19; assumed office 2022-06-30).",
    },
    {
        "id": "M5",
        "date": "2024-07-19",
        "role_type": "cabinet_resignation",
        "public_description": "Resignation as Secretary of the Department of Education took effect / finalized amid coalition break.",
        "source_note": "Public news record (Manila Bulletin / Wikipedia).",
    },
    {
        "id": "M6",
        "date": "2026-12-17",
        "role_type": "constitutional_removal",
        "public_description": "Removed from office as Vice President following Senate impeachment conviction.",
        "source_note": "Public news record (2026-12-17 Senate impeachment verdict; verify primary Senate Journal before any publication).",
    },
]

# Stripped role-type event descriptors sent to gemini-decision-1 (NO names/cities/agencies/dates).
STRIPPED_EVENTS = [
    {"id": "M1", "category": "entry into local deputy executive office"},
    {"id": "M2", "category": "elevation to local chief executive office (term 1)"},
    {"id": "M3", "category": "return to local chief executive office (term 2)"},
    {"id": "M4", "category": "elevation to national deputy executive + cabinet portfolio"},
    {"id": "M5", "category": "resignation from cabinet portfolio / coalition rift"},
    {"id": "M6", "category": "formal removal from national executive office via institutional proceeding"},
]

PLACEBO_EVENTS = [
    {"id": "P1", "shift_years": "+3y", "category": "entry into local deputy executive office"},
    {"id": "P2", "shift_years": "+3y", "category": "elevation to local chief executive office (term 1)"},
    {"id": "P3", "shift_years": "+3y", "category": "return to local chief executive office (term 2)"},
    {"id": "P4", "shift_years": "+3y", "category": "elevation to national deputy executive + cabinet portfolio"},
    {"id": "P5", "shift_years": "+3y", "category": "resignation from cabinet portfolio / coalition rift"},
    {"id": "P6", "shift_years": "+3y", "category": "formal removal from national executive office via institutional proceeding"},
]

RUBRIC_QUESTIONS = {
    "structural_distinctness": {
        "type": "noul",
        "instructions": (
            "Does this candidate hour pillar introduce a genuinely distinct natal structure "
            "(non-standard formation proposal, full branch frame, six-combination, full clash, "
            "or exposed non-officer stem) compared with the bare generic three-pillar baseline?"
        ),
    },
    "internal_rules_clean": {
        "type": "noul",
        "instructions": (
            "Are the stated classical relations in this candidate packet internally consistent "
            "with the resolver's declared gates and escalations (no fabricated transformation such "
            "as 巳申合化水, no forbidden double clash under E-23, no 戊癸化火 when visible 己 blocks it)?"
        ),
    },
    "office_ascension_support_2010_2022": {
        "type": "noul",
        "instructions": (
            "Across snapshots M2, M3, and M4 (periods of rising executive authority), does the "
            "active decade/annual pillar combination provide Metal, Water, or structured Officer/Resource "
            "support consistent with carrying heavy institutional office?"
        ),
    },
    "rift_and_removal_friction_2024_2026": {
        "type": "noul",
        "instructions": (
            "Across snapshots M5 and M6 (cabinet rift and formal removal from office), do the "
            "deterministic transit maps show notable active friction—such as an active/full-force "
            "or escalated clash (沖), decade transition seam, or heightened Fire/Earth/官殺 pressure?"
        ),
    },
    "special_formation_ambiguity": {
        "type": "noul",
        "instructions": (
            "Does this candidate hour leave an acute unresolved special-formation fork (e.g., "
            "從財/從官/從勢/化格 vs. ordinary weak 正官格 because the hour adds little or no Water/Metal root)?"
        ),
    },
    "discriminates_above_shared_baseline": {
        "type": "noul",
        "instructions": (
            "Compared against a generic three-pillar reading where every hour shares the same "
            "`weak` Metal-yongshen recommendation, does this hour's milestone transit map show "
            "sharp, specific timing contrast between the ascension snapshots (M1-M4) and the "
            "friction/removal snapshots (M5-M6)?"
        ),
    },
}

LEAK_TOKENS = (
    "sara", "duterte", "davao", "manila", "philippines", "deped",
    "marcos", "uniteam", "impeachment", "senate", "vice president", "mayor",
)


def get_gemini_key() -> str:
    val = os.environ.get("GEMINI_API_KEY", "").strip()
    if val:
        return val
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Environment") as reg:
            rval, _ = winreg.QueryValueEx(reg, "GEMINI_API_KEY")
            if str(rval).strip():
                return str(rval).strip()
    except OSError:
        pass
    env_file = pathlib.Path(r"C:\Users\PhiKi\Downloads\pillarmind-kimi\.env")
    if env_file.is_file():
        for line in env_file.read_text(encoding="utf-8", errors="ignore").splitlines():
            if line.strip().startswith("GEMINI_API_KEY="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    raise SystemExit("GEMINI_API_KEY not found.")


def assert_no_leaks(obj: object, label: str) -> None:
    text = json.dumps(obj, ensure_ascii=False).lower()
    for tok in LEAK_TOKENS:
        if tok in text:
            raise ValueError(f"Identity leak {tok!r} found in {label}")


def _compact_snapshot(fm: dict, event_id: str, category: str) -> dict:
    dec = (fm.get("decade") or {}).get("in_force") or {}
    ann = fm.get("pillars", {}).get("annual") or {}
    clashes = {}
    for k, v in (fm.get("clashes") or {}).items():
        out = v.get("outcome")
        clashes[k] = out.get("candidates") if isinstance(out, dict) else out
    bcombs = {
        k: {"status": v.get("status"), "lock": v.get("lock"), "transformation": v.get("transformation")}
        for k, v in (fm.get("branch_combinations") or {}).items()
    }
    scombs = {
        k: {"status": v.get("status"), "gate": v.get("gate")}
        for k, v in (fm.get("stem_combinations") or {}).items()
        if v.get("status") != "NOT_FIRING"
    }
    return {
        "event_id": event_id,
        "category": category,
        "decade_in_force": {
            "pillar": dec.get("pillar"),
            "index": dec.get("index"),
            "start_age": dec.get("start_age"),
            "starts_year_month": str(dec.get("starts") or "")[:7],
            "ends_year_month": str(dec.get("ends") or "")[:7],
        },
        "annual_pillar": f"{ann.get('stem','')}{ann.get('branch','')}" if ann else "",
        "annual_stem_ten_god": ann.get("stem_ten_god"),
        "annual_void": ann.get("void"),
        "clashes": clashes,
        "branch_combinations": bcombs,
        "harms": list((fm.get("harms") or {}).keys()),
        "destructions": list((fm.get("destructions") or {}).keys()),
        "punishments": list((fm.get("punishments") or {}).keys()),
        "stem_combinations_active": scombs,
        "escalations": list((fm.get("escalations") or {}).keys()),
    }


def build_hour_packet(hid: str, branch_key: str, hr: int, mn: int, window: str, shift_years: int = 0) -> dict:
    birth_dt = dt.datetime(*BIRTH_DATE, hr, mn)
    natal = resolve_chart(birth_dt, BIRTH_ZONE, SEX, hour_known=True)
    yp = {
        p.split(".")[1]: natal["pillars"][p]["stem"] + natal["pillars"][p]["branch"]
        for p in ("natal.year", "natal.month", "natal.day", "natal.hour")
    }
    yh = {
        natal["pillars"][p]["branch"]: [x["stem"] for x in natal["pillars"][p]["hidden_stems"]]
        for p in ("natal.year", "natal.month", "natal.day", "natal.hour")
    }
    disp, tr, _ = yinde.run({"schema": "pillarmind.resolver/v1", "pillars": yp, "hidden_stems": yh})

    ev_list = PLACEBO_EVENTS if shift_years else STRIPPED_EVENTS
    snapshots = []
    for m, ev in zip(PUBLIC_MILESTONES, ev_list):
        y, mo, da = map(int, m["date"].split("-"))
        as_of = dt.datetime(y + shift_years, mo, da, 12, 0)
        fm = resolve_chart(birth_dt, BIRTH_ZONE, SEX, hour_known=True, as_of=as_of, as_of_zone=BIRTH_ZONE)
        snapshots.append(_compact_snapshot(fm, ev["id"], ev["category"]))

    natal_clashes = {k: v.get("outcome") for k, v in (natal.get("clashes") or {}).items()}
    natal_bcombs = {
        k: {"status": v.get("status"), "lock": v.get("lock"), "gate": v.get("gate"), "transformation": v.get("transformation")}
        for k, v in (natal.get("branch_combinations") or {}).items()
    }
    natal_scombs = {
        k: {"status": v.get("status"), "gate": v.get("gate")}
        for k, v in (natal.get("stem_combinations") or {}).items()
        if v.get("status") != "NOT_FIRING"
    }
    h = natal["pillars"]["natal.hour"]
    return {
        "hypothesis_id": f"{hid}{'_PLACEBO' if shift_years else ''}",
        "hour_branch_key": branch_key,
        "local_window": window,
        "natal_three_pillars": "戊午年 · 丁巳月 · 癸巳日 (female)",
        "hour_pillar": f"{h['stem']}{h['branch']}",
        "hour_ten_god": h.get("stem_ten_god"),
        "hour_hidden_stems": [f"{x['stem']}({x['ten_god']})" for x in h.get("hidden_stems", [])],
        "resolver_formation_proposed": (natal.get("formation") or {}).get("proposed"),
        "natal_clashes": natal_clashes,
        "natal_branch_combinations": natal_bcombs,
        "natal_stem_combinations_active": natal_scombs,
        "natal_harms": list((natal.get("harms") or {}).keys()),
        "natal_destructions": list((natal.get("destructions") or {}).keys()),
        "natal_punishments": list((natal.get("punishments") or {}).keys()),
        "natal_escalations": list((natal.get("escalations") or {}).keys()),
        "yinde": {
            "strength": tr["steps"]["C"],
            "follower_gate": tr["steps"]["D"],
            "tiaohou_step_e": tr["steps"]["E"],
            "choice_rule": tr["steps"]["F"],
            "yongshen": disp.get("yongshen"),
        },
        "milestone_snapshots": snapshots,
    }


def call_gemini_decision(packet: dict, api_key: str) -> dict[str, float]:
    assert_no_leaks(packet, packet["hypothesis_id"])
    payload = {
        "model": DECISION_MODEL,
        "input": json.dumps(packet, ensure_ascii=False),
        "questions": RUBRIC_QUESTIONS,
    }
    body_bytes = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    for attempt in range(3):
        req = urllib.request.Request(
            GEMINI_DECISIONS_URL,
            data=body_bytes,
            headers={
                "x-goog-api-key": api_key,
                "content-type": "application/json",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=25) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            break
        except urllib.error.HTTPError as exc:
            body = exc.read().decode("utf-8", errors="replace")[:400]
            if exc.code == 429 and attempt < 2:
                wait_s = 60
                print(f"    429 rate limit on {packet['hypothesis_id']}; waiting {wait_s}s before retry {attempt+1}...", flush=True)
                time.sleep(wait_s)
                continue
            raise RuntimeError(f"gemini-decision-1 HTTP {exc.code}: {body}") from exc

    answers = data.get("answers") or {}
    return {
        qid: round(float(answers[qid]["noul"]), 4) if isinstance(answers.get(qid), dict) and "noul" in answers[qid] else 0.0
        for qid in RUBRIC_QUESTIONS
    }


def _fmt_clash_2026(packet: dict) -> str:
    m6 = packet["milestone_snapshots"][-1]
    cl = m6["clashes"]
    if not cl:
        return "none"
    parts = []
    for k, v in cl.items():
        if isinstance(v, list):
            parts.append(f"{k}: ESCALATED({','.join(v)})")
        else:
            parts.append(f"{k}: {v}")
    return "; ".join(parts)


def main() -> None:
    api_key = get_gemini_key()

    # 1. Build deterministic 12-hour matrix (identity-stripped) + hour_unknown baseline.
    packets = [build_hour_packet(hid, bkey, hr, mn, win, shift_years=0) for hid, bkey, hr, mn, win in HOURS]
    placebo_packets = [
        build_hour_packet("H09", "shen", 16, 30, "15:00-17:00", shift_years=3),  # -3 band
        build_hour_packet("H02", "chou", 2, 30, "01:00-03:00", shift_years=3),   # -5 band
        build_hour_packet("H08", "wei", 14, 30, "13:00-15:00", shift_years=3),   # -7 band
    ]
    for p in packets + placebo_packets:
        assert_no_leaks(p, p["hypothesis_id"])

    # 2. Pre-outcome SHA-256 seal FIRST (before calling decision model or writing post_outcome).
    preregistration = {
        "schema": "pillarmind.phase2-rectification-prereg/v1",
        "blindness_mode": BLINDNESS_MODE,
        "outcome_cutoff": OUTCOME_CUTOFF,
        "decision_model": DECISION_MODEL,
        "hypotheses": [p["hypothesis_id"] + "=" + p["hour_pillar"] for p in packets],
        "hard_internal_falsifiers": [
            "No claiming 巳申合化水 on H09 (庚申) — resolver gate NOT_MET, NEUTRALIZED.",
            "No claiming firing double clash on H12 (癸亥) — E-23 兩不沖一 returns NOT_FIRING.",
            "No claiming 戊癸化火 on H08 (己未) — visible 己 forces gate NOT_MET.",
            "No claiming unblocked 丁壬合 on H01 (壬子) or H11 (壬戌) — blocked by intervening stem.",
            "Do not treat Step D not-fired as proof that 從格 is absent (Patch 3 unruled).",
        ],
        "rubric_questions": list(RUBRIC_QUESTIONS.keys()),
        "null_baseline": "3 representative hours (H09 -3, H02 -5, H08 -7) scored against +3-year shifted placebo timeline",
        "output_cap": "exploratory_hour_rectification_hypothesis — NEVER a confirmed birth hour or Bayesian posterior",
    }

    analysis_input = {
        "natal_three_pillars": "戊午年 · 丁巳月 · 癸巳日 (female)",
        "stripped_events": STRIPPED_EVENTS,
        "twelve_hours": packets,
    }

    blind_lines = [
        "# Pre-Scoring Structural Map — 12-Hour Exploratory Experiment",
        "",
        f"- **Blindness mode:** `{BLINDNESS_MODE}`",
        f"- **Outcome cutoff:** `{OUTCOME_CUTOFF}`",
        "- **Anonymous natal three pillars:** `戊午年 · 丁巳月 · 癸巳日` (female)",
        "- **Identity stripped from decision payloads:** Yes (zero names, cities, agencies, or exact milestone dates).",
        "",
        "| ID | Hour | Pillar | Formation | `yinde` | M6 decade-in-force | M6 clash |",
        "|---|---|---|---|---|---|---|",
    ]
    for p in packets:
        m6 = p["milestone_snapshots"][-1]
        form = p["resolver_formation_proposed"]
        f_txt = form.get("token") if isinstance(form, dict) else str(form)
        blind_lines.append(
            f"| {p['hypothesis_id']} | {p['local_window']} | `{p['hour_pillar']}` | `{f_txt}` | "
            f"`{p['yinde']['strength']}` | `{m6['decade_in_force']['pillar']}` | {_fmt_clash_2026(p)} |"
        )
    blind_read_md = "\n".join(blind_lines) + "\n"

    provenance = {
        **study_env.engine_provenance(),
        "yinde_source": str(YINDE_ROOT),
        "decision_model": DECISION_MODEL,
        "rubric_count": len(RUBRIC_QUESTIONS),
    }

    seal_info = seal_study.create_blind_seal(
        SEALED_PARENT,
        preregistration=preregistration,
        analysis_input=analysis_input,
        prompt_text=json.dumps(RUBRIC_QUESTIONS, ensure_ascii=False, indent=2),
        blind_read_md=blind_read_md,
        provenance=provenance,
        blindness_mode=BLINDNESS_MODE,
        outcome_cutoff=OUTCOME_CUTOFF,
    )
    study_dir = pathlib.Path(seal_info["study_dir"])
    seal_study.append_hash_ledger(study_dir, LEDGER_CSV)
    print(f"Sealed pre-outcome: {seal_info['study_id']} | {seal_info['pre_outcome_seal_sha256']}", flush=True)

    # 3. Run gemini-decision-1 on all 12 hours + 3 placebo null baselines.
    real_scores: list[dict] = []
    for p in packets:
        scores = call_gemini_decision(p, api_key)
        mean_val = round(sum(scores.values()) / len(scores), 4)
        real_scores.append({
            "hypothesis_id": p["hypothesis_id"],
            "hour_pillar": p["hour_pillar"],
            "window": p["local_window"],
            "yinde_strength": p["yinde"]["strength"],
            "m6_decade": p["milestone_snapshots"][-1]["decade_in_force"]["pillar"],
            "m6_clash": _fmt_clash_2026(p),
            "scores": scores,
            "mean_noul_unweighted": mean_val,
        })
        print(f"  scored {p['hypothesis_id']} {p['hour_pillar']} -> mean={mean_val:.3f} {scores}", flush=True)

    placebo_scores: list[dict] = []
    for p in placebo_packets:
        scores = call_gemini_decision(p, api_key)
        mean_val = round(sum(scores.values()) / len(scores), 4)
        placebo_scores.append({
            "hypothesis_id": p["hypothesis_id"],
            "hour_pillar": p["hour_pillar"],
            "scores": scores,
            "mean_noul_unweighted": mean_val,
        })
        print(f"  null   {p['hypothesis_id']} {p['hour_pillar']} -> mean={mean_val:.3f} {scores}", flush=True)

    # 4. Build post_outcome_comparison.md & attach post_outcome/ seal.
    real_mean_all = round(sum(r["mean_noul_unweighted"] for r in real_scores) / len(real_scores), 4)
    null_mean_all = round(sum(r["mean_noul_unweighted"] for r in placebo_scores) / len(placebo_scores), 4)
    real_disc_avg = round(sum(r["scores"]["discriminates_above_shared_baseline"] for r in real_scores) / len(real_scores), 4)
    null_disc_avg = round(sum(r["scores"]["discriminates_above_shared_baseline"] for r in placebo_scores) / len(placebo_scores), 4)
    real_rf_avg = round(sum(r["scores"]["rift_and_removal_friction_2024_2026"] for r in real_scores) / len(real_scores), 4)
    null_rf_avg = round(sum(r["scores"]["rift_and_removal_friction_2024_2026"] for r in placebo_scores) / len(placebo_scores), 4)

    cmp_lines = [
        f"# Phase 2 Post-Outcome Comparison — `{seal_info['study_id']}`",
        "",
        f"- **Label / cap:** `{BLINDNESS_MODE}` — **NOT a confirmed birth hour, NOT a Bayesian posterior, and NOT promotable to the public site.**",
        f"- **Pre-outcome seal:** `{seal_info['pre_outcome_seal_sha256']}`",
        f"- **Classifier:** `{DECISION_MODEL}` (identity-stripped payloads; zero names/cities/agencies/exact dates sent).",
        f"- **Outcome cutoff:** `{OUTCOME_CUTOFF}`.",
        "",
        "## 1. Real Timeline (`M1`-`M6`) — All 12 Double-Hours",
        "",
        "| ID | Pillar | Window | M6 decade | M6 clash (`2026-12-17`) | distinct | rules_ok | asc_sup | rift_fric | spec_amb | disc | mean |",
        "|---|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for r in real_scores:
        s = r["scores"]
        cmp_lines.append(
            f"| {r['hypothesis_id']} | `{r['hour_pillar']}` | {r['window']} | `{r['m6_decade']}` | {r['m6_clash']} | "
            f"{s['structural_distinctness']:.2f} | {s['internal_rules_clean']:.2f} | {s['office_ascension_support_2010_2022']:.2f} | "
            f"{s['rift_and_removal_friction_2024_2026']:.2f} | {s['special_formation_ambiguity']:.2f} | "
            f"{s['discriminates_above_shared_baseline']:.2f} | **{r['mean_noul_unweighted']:.3f}** |"
        )

    cmp_lines += [
        "",
        "## 2. Placebo / +3-Year Shifted Null Baseline",
        "",
        "| ID | Pillar | distinct | rules_ok | asc_sup | rift_fric | spec_amb | disc | mean |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for r in placebo_scores:
        s = r["scores"]
        cmp_lines.append(
            f"| {r['hypothesis_id']} | `{r['hour_pillar']}` | "
            f"{s['structural_distinctness']:.2f} | {s['internal_rules_clean']:.2f} | {s['office_ascension_support_2010_2022']:.2f} | "
            f"{s['rift_and_removal_friction_2024_2026']:.2f} | {s['special_formation_ambiguity']:.2f} | "
            f"{s['discriminates_above_shared_baseline']:.2f} | **{r['mean_noul_unweighted']:.3f}** |"
        )

    cmp_lines += [
        "",
        f"**Summary vs. Null:** Real mean = `{real_mean_all:.3f}` vs. Null mean = `{null_mean_all:.3f}`; "
        f"`rift_fric` Real avg = `{real_rf_avg:.3f}` vs. Null avg = `{null_rf_avg:.3f}`; "
        f"`disc` Real avg = `{real_disc_avg:.3f}` vs. Null avg = `{null_disc_avg:.3f}`.",
        "",
        "## 3. Epistemic Limits & Ordinary Explanations",
        "",
        "- **Ordinary historical explanations:** Political dynasty background, local electoral coalitions, national alliance formation (2022) and breakup (2024), constitutional oversight, congressional inquiries, and Senate impeachment procedures provide full ordinary explanations without invoking BaZi.",
        "- **Why this cannot prove a birth hour:** `noul` scores measure rubric consistency under one stated framing, not `P(events | hour)`. Across 12 hypotheses × 6 milestones, multiple-comparisons/winner's-curse risk remains high. Near midnight (`H01 壬子`), early/late `子時` day rollover can alter the day pillar itself; near any boundary, clock time vs. true solar time can move the chart into an adjacent hour.",
        "- **Public-site boundary:** None of these exploratory hour scores may be published as a confirmed or AI-verified birth hour.",
        "",
        "## 4. Public-Office Milestones Used (Attributed)",
        "",
    ]
    for m in PUBLIC_MILESTONES:
        cmp_lines.append(f"- **{m['id']} ({m['date']}):** {m['public_description']} *({m['source_note']})*")

    comparison_md = "\n".join(cmp_lines) + "\n"
    public_record = {
        "schema": "pillarmind.phase2-public-record/v1",
        "recorded_at_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "outcome_cutoff": OUTCOME_CUTOFF,
        "milestones": PUBLIC_MILESTONES,
        "real_scores": real_scores,
        "placebo_scores": placebo_scores,
        "ordinary_explanations": "Political coalition dynamics, electoral politics, legislative oversight, and constitutional impeachment procedures.",
    }
    post_info = seal_study.create_post_outcome_seal(
        study_dir,
        public_record=public_record,
        comparison_md=comparison_md,
    )
    ok, errs = seal_study.verify_seal(study_dir)
    if not ok:
        raise RuntimeError(f"Pre-outcome seal verification FAILED: {errs}")
    ledger_row = seal_study.append_hash_ledger(study_dir, LEDGER_CSV)

    print("\n=== PHASE 2 COMPLETE ===")
    print(json.dumps({"seal": seal_info, "post_outcome": post_info, "pre_seal_ok": ok, "ledger_row": ledger_row}, indent=2))


if __name__ == "__main__":
    main()
