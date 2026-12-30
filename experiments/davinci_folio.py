"""Reusable Layers 7-10 Da Vinci Folio engine for PillarMind Private Study.

Builds a deterministic, inspectable research folio beyond the public 1-6 Terrain Mirror:
  - Layer 7: Separate birth-data provenance from textual witness provenance, plus
             `hour_known=True` vs. `hour_known=False` ablation.
  - Layer 8: Multi-school structural claim ledger (keeps `格局`, `扶抑`, `調候`,
             open escalations, and counter-readings separate).
  - Layer 9: Complete astronomical `節`-to-`節` sweep (e.g., 36 intervals across
             3 `立春` years), explicitly preserving quiet/null windows and
             separating retrospective / active_boundary / prospective windows.
  - Layer 10: Identity-stripped decoy cohort generator, honesty-label metadata,
              prospective scorecard template, and optional immutable sealing.

Zero hardcoded local user paths. Zero LLM calls inside deterministic math.
"""
from __future__ import annotations

import datetime as dt
import json
import pathlib
import random
import sys
from typing import Any

STUDY_ROOT = pathlib.Path(__file__).resolve().parent.parent
if str(STUDY_ROOT) not in sys.path:
    sys.path.insert(0, str(STUDY_ROOT))

import study_env  # noqa: E402, F401
from dual_slot_yinde import evaluate_dual_slot  # noqa: E402
from lunar_python import Solar  # noqa: E402
from resolver import resolve_chart  # noqa: E402
from seal_study import append_hash_ledger, create_blind_seal  # noqa: E402
from tiaohou_table import lookup_tiaohou  # noqa: E402

CST_TZ = dt.timezone(dt.timedelta(hours=8))

# (Simplified key used by lunar_python, Traditional Chinese display label)
JIE_SEQUENCE: tuple[tuple[str, str], ...] = (
    ("立春", "立春"),
    ("惊蛰", "驚蟄"),
    ("清明", "清明"),
    ("立夏", "立夏"),
    ("芒种", "芒種"),
    ("小暑", "小暑"),
    ("立秋", "立秋"),
    ("白露", "白露"),
    ("寒露", "寒露"),
    ("立冬", "立冬"),
    ("大雪", "大雪"),
    ("小寒", "小寒"),
)


def _solar_to_utc(solar_obj: Any) -> dt.datetime:
    """Convert a lunar_python Solar object (UTC+8 CST) to a timezone-aware UTC datetime."""
    parts = solar_obj.toYmdHms()  # "YYYY-MM-DD HH:MM:SS"
    cst = dt.datetime.strptime(parts, "%Y-%m-%d %H:%M:%S").replace(tzinfo=CST_TZ)
    return cst.astimezone(dt.timezone.utc)


def _parse_utc(iso_str: str) -> dt.datetime:
    parsed = dt.datetime.fromisoformat(iso_str.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        return parsed.replace(tzinfo=dt.timezone.utc)
    return parsed.astimezone(dt.timezone.utc)


def jie_intervals(start_year: int = 2026, years: int = 3) -> list[dict]:
    """Return exact monotonic `節`-to-`節` intervals from `立春 start_year` to `立春 start_year+years`."""
    if years < 1:
        raise ValueError("years must be >= 1")

    # Cache JieQi tables for each needed Gregorian year (need start_year .. start_year + years).
    tables: dict[int, dict[str, dt.datetime]] = {}
    for y in range(start_year, start_year + years + 1):
        jt = Solar.fromYmdHms(y, 6, 15, 12, 0, 0).getLunar().getJieQiTable()
        tables[y] = {simp: _solar_to_utc(jt[simp]) for simp, _ in JIE_SEQUENCE}

    boundaries: list[tuple[int, str, dt.datetime]] = []
    for y in range(start_year, start_year + years):
        for idx, (simp, trad) in enumerate(JIE_SEQUENCE):
            # 小寒 (idx == 11) for BaZi year `y` occurs in January of Gregorian year `y + 1`.
            cal_year = y + 1 if simp == "小寒" else y
            boundaries.append((y, trad, tables[cal_year][simp]))
    closing_lichun = tables[start_year + years]["立春"]

    intervals: list[dict] = []
    for i, (bazi_year, trad_name, start_utc) in enumerate(boundaries):
        end_utc = boundaries[i + 1][2] if i + 1 < len(boundaries) else closing_lichun
        if not (start_utc < end_utc):
            raise RuntimeError(f"Non-monotonic Jie boundary at {bazi_year} {trad_name}: {start_utc} >= {end_utc}")
        midpoint = start_utc + (end_utc - start_utc) / 2
        intervals.append(
            {
                "index": i + 1,
                "relative_id": f"T{i:02d}",
                "bazi_year": bazi_year,
                "jie_name": trad_name,
                "start_utc": start_utc.isoformat(),
                "end_utc": end_utc.isoformat(),
                "sample_utc": midpoint.replace(microsecond=0).isoformat(),
            }
        )
    return intervals


def _pillar_str(p: dict | None) -> str:
    if not p:
        return ""
    return f"{p.get('stem', '')}{p.get('branch', '')}"


def _compact_pillars(fm: dict) -> dict[str, str]:
    pillars = fm.get("pillars") or {}
    return {
        k: _pillar_str(pillars.get(k))
        for k in ("natal.year", "natal.month", "natal.day", "natal.hour")
        if k in pillars
    }


def _active_keys(mapping: dict | None) -> list[str]:
    if not mapping:
        return []
    out: list[str] = []
    for key, val in sorted(mapping.items()):
        if isinstance(val, dict):
            status = val.get("status")
            outcome = val.get("outcome")
            if status == "NOT_FIRING":
                continue
            if outcome == "NOT_FIRING":
                continue
            if isinstance(outcome, dict) and outcome.get("token") == "NOT_FIRING":
                continue
        out.append(key)
    return out


def _fmt_tok(val: Any) -> str:
    if val is None:
        return ""
    if isinstance(val, dict):
        return str(val.get("token") or val.get("status") or json.dumps(val, ensure_ascii=False))
    return str(val)


def _format_relation_summary(fm: dict) -> dict[str, list[str]]:
    bcombs: list[str] = []
    for k, v in sorted((fm.get("branch_combinations") or {}).items()):
        st = _fmt_tok(v.get("status")) if isinstance(v, dict) else ""
        if st == "NOT_FIRING":
            continue
        lock = _fmt_tok(v.get("lock")) if isinstance(v, dict) else ""
        trans = _fmt_tok(v.get("transformation")) if isinstance(v, dict) else ""
        parts = [p for p in (st, f"lock={lock}" if lock else "", f"trans={trans}" if trans else "") if p]
        bcombs.append(f"{k} ({', '.join(parts)})" if parts else k)

    scombs: list[str] = []
    for k, v in sorted((fm.get("stem_combinations") or {}).items()):
        st = _fmt_tok(v.get("status")) if isinstance(v, dict) else ""
        if st == "NOT_FIRING":
            continue
        gate = _fmt_tok(v.get("gate")) if isinstance(v, dict) else ""
        parts = [p for p in (st, f"gate={gate}" if gate else "") if p]
        scombs.append(f"{k} ({', '.join(parts)})" if parts else k)

    def _outcome_rows(section: str) -> list[str]:
        rows: list[str] = []
        for k, v in sorted((fm.get(section) or {}).items()):
            if not isinstance(v, dict):
                rows.append(k)
                continue
            out = v.get("outcome")
            if isinstance(out, dict):
                tok = out.get("token") or out.get("status") or ""
                if tok == "NOT_FIRING":
                    continue
                cands = out.get("candidates")
                extra = f"{tok}: {cands}" if cands else str(tok)
            else:
                if out == "NOT_FIRING":
                    continue
                extra = str(out)
            rows.append(f"{k} ({extra})" if extra else k)
        return rows

    return {
        "branch_combinations": bcombs,
        "stem_combinations": scombs,
        "clashes": _outcome_rows("clashes"),
        "harms": _outcome_rows("harms"),
        "destructions": _outcome_rows("destructions"),
        "punishments": _outcome_rows("punishments"),
        "escalations": sorted((fm.get("escalations") or {}).keys()),
    }


def _tiaohou_provenance(dm_stem: str, month_branch: str) -> dict:
    entry = lookup_tiaohou(dm_stem, month_branch)
    return {
        "slot": f"{dm_stem}/{month_branch}",
        "text_status": entry.text_status,
        "applicability_status": entry.applicability_status,
        "encoding_status": entry.encoding_status,
        "engine_eligible": entry.engine_eligible,
        "witness_count": len(entry.witnesses),
        "caveats": entry.caveats,
    }


def build_provenance_and_ablation(subject: dict) -> dict:
    """Layer 7: Separate birth-data & textual provenance, plus hour-on vs hour-off ablation."""
    birth: dt.datetime = subject["birth_local"]
    tz: str = subject["tz"]
    sex: str | None = subject.get("sex")
    has_hour = bool(subject.get("hour_known", True))

    fm_off = resolve_chart(birth, tz, sex, hour_known=False)
    ds_off = evaluate_dual_slot(fm_off)
    pillars_off = _compact_pillars(fm_off)
    rel_off = _format_relation_summary(fm_off)

    dm_stem = fm_off["day_master"]
    month_branch = pillars_off["natal.month"][1]
    th_prov = _tiaohou_provenance(dm_stem, month_branch)

    fm_on = resolve_chart(birth, tz, sex, hour_known=True) if has_hour else None
    ds_on = evaluate_dual_slot(fm_on) if fm_on is not None else None
    pillars_on = _compact_pillars(fm_on) if fm_on is not None else None
    rel_on = _format_relation_summary(fm_on) if fm_on is not None else None

    diffs: dict[str, Any] = {}
    if fm_on is not None and rel_on is not None:
        for field in ("branch_combinations", "stem_combinations", "clashes", "harms", "destructions", "punishments", "escalations"):
            on_set = set(rel_on[field])
            off_set = set(rel_off[field])
            if on_set != off_set:
                diffs[field] = {
                    "only_with_hour": sorted(on_set - off_set),
                    "only_without_hour": sorted(off_set - on_set),
                }
        form_on = (fm_on.get("formation") or {}).get("proposed")
        form_off = (fm_off.get("formation") or {}).get("proposed")
        if form_on != form_off:
            diffs["formation_proposed"] = {"with_hour": form_on, "without_hour": form_off}
        diffs["fuyi_verification_status"] = {
            "with_hour": ds_on["fuyi_yongshen"]["verification_status"] if ds_on else None,
            "without_hour": ds_off["fuyi_yongshen"]["verification_status"],
        }

    return {
        "birth_provenance": {
            "label": subject.get("label", "unnamed"),
            "birth_local": birth.isoformat(sep=" "),
            "tz": tz,
            "sex": sex,
            "hour_known_input": has_hour,
            "source_class": subject.get("source_class", "unspecified"),
            "source_note": subject.get("source_note", ""),
        },
        "textual_provenance": {
            "tiaohou_entry": th_prov,
            "note": "Birth-time source status and classical text witness status are tracked separately.",
        },
        "with_hour": (
            {
                "pillars": pillars_on,
                "formation": fm_on.get("formation"),
                "relations": rel_on,
                "dual_slot": ds_on,
                "fm": fm_on,
            }
            if fm_on is not None
            else None
        ),
        "without_hour": {
            "pillars": pillars_off,
            "formation": fm_off.get("formation"),
            "relations": rel_off,
            "dual_slot": ds_off,
            "fm": fm_off,
        },
        "hour_ablation_diffs": diffs,
    }


def build_claim_ledger(ablation: dict) -> list[dict]:
    """Layer 8: Multi-school structural claim ledger with hour-dependency and counter-readings."""
    ref = ablation["with_hour"] or ablation["without_hour"]
    off = ablation["without_hour"]
    fm_ref = ref["fm"]
    fm_off = off["fm"]
    diffs = ablation["hour_ablation_diffs"]

    claims: list[dict] = []

    # 1. Formation & special formation gate (《子平真詮》)
    form_ref = fm_ref.get("formation") or {}
    form_off = fm_off.get("formation") or {}
    claims.append(
        {
            "claim_id": "CLM-FORMATION",
            "school": "《子平真詮》 / resolver",
            "category": "month_command_formation",
            "summary": f"Month Command={form_ref.get('month_command')}; status={form_ref.get('status')}; combos={form_ref.get('combinations')}",
            "gates_status": str((form_ref.get("proposed") or {}).get("pending") or form_ref.get("proposed")),
            "hour_dependent": form_ref.get("combinations") != form_off.get("combinations") or form_ref.get("proposed") != form_off.get("proposed"),
            "counter_reading": "Check standard Month-Command / 建祿 / 印 interpretations side by side; never double-count the month branch across rules.",
            "permitted_scope": "structural_hypothesis_only",
        }
    )
    sfg = form_ref.get("special_formation_gate") or {}
    claims.append(
        {
            "claim_id": "CLM-SPECIAL-GATE",
            "school": "《子平真詮》 / Patch 3",
            "category": "special_formation_gate",
            "summary": sfg.get("pending", "not evaluated"),
            "gates_status": sfg.get("token", "UNKNOWN"),
            "hour_dependent": False,
            "counter_reading": "Standard structure cannot be asserted as excluding 化格/從格/專旺格 until Patch 3 / E-19 criteria are ruled.",
            "permitted_scope": "open_escalation",
        }
    )

    # 2. Natal interactions across branch combinations, stem combinations, clashes, harms, destructions, punishments
    rel_ref = ref["relations"]
    rel_off = off["relations"]
    for category, label in (
        ("branch_combinations", "branch_combination"),
        ("stem_combinations", "stem_combination"),
        ("clashes", "clash"),
        ("harms", "harm"),
        ("destructions", "destruction"),
        ("punishments", "punishment"),
    ):
        off_set = set(rel_off[category])
        for idx, item in enumerate(rel_ref[category], start=1):
            claims.append(
                {
                    "claim_id": f"CLM-{label.upper()}-{idx}",
                    "school": "resolver interaction rules",
                    "category": label,
                    "summary": item,
                    "gates_status": "OPEN" if ("ESCALATED" in item or "NOT_MET" in item or "OPEN" in item) else "DECLARED_RULE",
                    "hour_dependent": item not in off_set,
                    "counter_reading": "Resolver lock/elimination precedence is rule-set-specific; other classical schools differ on whether 合/會 suspends 刑/沖/害/破.",
                    "permitted_scope": "structural_mechanism_not_event",
                }
            )

    # 3. Open escalations
    for esc_key, esc_val in sorted((fm_ref.get("escalations") or {}).items()):
        claims.append(
            {
                "claim_id": f"CLM-ESC-{esc_key}",
                "school": "resolver escalation registry",
                "category": "escalation",
                "summary": f"{esc_key}: {esc_val.get('subject') or esc_val.get('note', '')}",
                "gates_status": esc_val.get("token", "ESCALATED"),
                "hour_dependent": esc_key not in (fm_off.get("escalations") or {}),
                "counter_reading": f"Candidates: {esc_val.get('candidates')}",
                "permitted_scope": "unresolved_do_not_flatten",
            }
        )

    # 4. Dual-slot 扶抑 vs 調候
    ds_ref = ref["dual_slot"]
    fy = ds_ref["fuyi_yongshen"]
    th = ds_ref["tiaohou_yongshen"]
    claims.append(
        {
            "claim_id": "CLM-FUYI",
            "school": fy["school"],
            "category": "fuyi_yongshen",
            "summary": f"strength={fy['strength_heuristic']}, element={fy['element']}, stem={fy['stem']}, rule={fy['rule']}",
            "gates_status": fy["verification_status"],
            "hour_dependent": diffs.get("fuyi_verification_status", {}).get("with_hour") != diffs.get("fuyi_verification_status", {}).get("without_hour"),
            "counter_reading": fy["caveats"],
            "permitted_scope": "provisional_review_only" if fy["review_flag"] else "declared_rule",
        }
    )
    claims.append(
        {
            "claim_id": "CLM-TIAOHOU",
            "school": th["school"],
            "category": "tiaohou_yongshen",
            "summary": f"{th['day_stem']}/{th['month_branch']} ({th['season_kind']}); text_status={th['text_status']}; applicability={th['applicability_status']}",
            "gates_status": "ELIGIBLE" if th["engine_eligible"] else "NON_OPERATIONAL",
            "hour_dependent": False,
            "counter_reading": th["caveats"],
            "permitted_scope": "diagnostic_only_until_scan_verified" if not th["engine_eligible"] else "eligible_climate_slot",
        }
    )
    return claims


def build_jie_atlas(
    subject: dict,
    *,
    start_year: int = 2026,
    years: int = 3,
    outcome_cutoff_utc: str = "2026-12-30T00:00:00+00:00",
    hour_known: bool = True,
) -> list[dict]:
    """Layer 9: Full `節`-to-`節` sweep preserving nulls, quiet windows, and window classification."""
    birth: dt.datetime = subject["birth_local"]
    tz: str = subject["tz"]
    sex: str | None = subject.get("sex")
    cutoff = _parse_utc(outcome_cutoff_utc)

    rows: list[dict] = []
    for iv in jie_intervals(start_year=start_year, years=years):
        s_dt = _parse_utc(iv["start_utc"])
        e_dt = _parse_utc(iv["end_utc"])
        mid_naive = _parse_utc(iv["sample_utc"]).replace(tzinfo=None)
        if e_dt <= cutoff:
            wclass = "retrospective"
        elif s_dt < cutoff < e_dt:
            wclass = "active_boundary"
        else:
            wclass = "prospective"

        fm = resolve_chart(
            birth,
            tz,
            sex,
            as_of=mid_naive,
            as_of_zone="UTC",
            layers=("decade", "annual", "monthly"),
            hour_known=hour_known,
        )
        rel = _format_relation_summary(fm)
        pillars = fm.get("pillars") or {}
        active_friction = rel["clashes"] + rel["harms"] + rel["destructions"] + rel["punishments"]
        quiet = (not active_friction) and (not rel["escalations"])

        rows.append(
            {
                **iv,
                "window_class": wclass,
                "decade_pillar": _pillar_str(pillars.get("decade")),
                "annual_pillar": _pillar_str(pillars.get("annual")),
                "monthly_pillar": _pillar_str(pillars.get("monthly")),
                "branch_combinations": rel["branch_combinations"],
                "stem_combinations": rel["stem_combinations"],
                "clashes": rel["clashes"],
                "harms": rel["harms"],
                "destructions": rel["destructions"],
                "punishments": rel["punishments"],
                "escalations": rel["escalations"],
                "quiet_window": quiet,
            }
        )
    return rows


def build_decoy_batch(
    target_spec: dict,
    decoy_specs: list[dict],
    *,
    seed: int = 20261230,
) -> tuple[list[dict], dict]:
    """Layer 10: Build a shuffled identity-stripped batch + separate custodian key."""
    combined = [{"role": "target", **target_spec}] + [{"role": f"decoy_{i+1}", **d} for i, d in enumerate(decoy_specs)]
    rng = random.Random(seed)
    rng.shuffle(combined)

    masked_batch: list[dict] = []
    custodian_map: dict[str, dict] = {}
    for idx, spec in enumerate(combined, start=1):
        code = f"C{idx:02d}"
        hk = bool(spec.get("hour_known", True))
        fm = resolve_chart(spec["birth_local"], spec["tz"], spec.get("sex"), hour_known=hk)
        rel = _format_relation_summary(fm)
        masked_batch.append(
            {
                "chart_code": code,
                "hour_known": hk,
                "natal_pillars": _compact_pillars(fm),
                "day_master": fm["day_master"],
                "month_command": (fm.get("formation") or {}).get("month_command"),
                "formation_status": (fm.get("formation") or {}).get("status"),
                "branch_combinations": rel["branch_combinations"],
                "stem_combinations": rel["stem_combinations"],
                "escalations": rel["escalations"],
            }
        )
        custodian_map[code] = {
            "role": spec["role"],
            "label": spec.get("label", spec["role"]),
            "birth_local": spec["birth_local"].isoformat(sep=" "),
            "tz": spec["tz"],
            "hour_known": hk,
        }

    custodian_key = {
        "seed": seed,
        "batch_size": len(masked_batch),
        "mapping": custodian_map,
    }
    return masked_batch, custodian_key


def build_folio(
    subject: dict,
    *,
    decoy_specs: list[dict] | None = None,
    start_year: int = 2026,
    years: int = 3,
    outcome_cutoff_utc: str = "2026-12-30T00:00:00+00:00",
    honesty_label: str = "sealed_identity_known_mixed_prospective",
    seed: int = 20261230,
) -> dict:
    """Assemble the full Layers 7-10 Da Vinci Folio dictionary."""
    ablation = build_provenance_and_ablation(subject)
    claims = build_claim_ledger(ablation)
    atlas_on = (
        build_jie_atlas(
            subject,
            start_year=start_year,
            years=years,
            outcome_cutoff_utc=outcome_cutoff_utc,
            hour_known=True,
        )
        if subject.get("hour_known", True)
        else []
    )
    atlas_off = build_jie_atlas(
        subject,
        start_year=start_year,
        years=years,
        outcome_cutoff_utc=outcome_cutoff_utc,
        hour_known=False,
    )
    decoy_batch, custodian_key = (
        build_decoy_batch(subject, decoy_specs, seed=seed) if decoy_specs else ([], {})
    )

    return {
        "schema": "pillarmind.davinci-folio/v1",
        "honesty_label": honesty_label,
        "outcome_cutoff_utc": outcome_cutoff_utc,
        "provenance": study_env.engine_provenance(),
        "layer7_ablation": ablation,
        "layer8_claim_ledger": claims,
        "layer9_atlas_with_hour": atlas_on,
        "layer9_atlas_without_hour": atlas_off,
        "layer10_decoy_batch": decoy_batch,
        "layer10_custodian_key": custodian_key,
    }


def _short_cell(items: list[str]) -> str:
    if not items:
        return "—"
    return "; ".join(items).replace("|", "/")


def render_folio_markdown(folio: dict, *, notes_md: str = "") -> str:
    """Render an inspectable UTF-8 Markdown folio (keeps private custodian key summary-only)."""
    ab = folio["layer7_ablation"]
    bp = ab["birth_provenance"]
    tp = ab["textual_provenance"]["tiaohou_entry"]
    prov = folio["provenance"]

    lines: list[str] = [
        f"# Da Vinci Study Folio — {bp['label']}",
        "",
        "> **Private Research Notebook (Layers 7–10)** — Structural timing hypotheses and open questions only. "
        "Zero moral, medical, mortality, legal, or financial verdicts. Ordinary historical and institutional causes "
        "always carry full weight.",
        "",
        "## Folio Metadata & Honesty Label",
        "",
        f"- **Schema:** `{folio['schema']}`",
        f"- **Honesty Label:** `{folio['honesty_label']}` (`identity_known=true`, `LLM_recognition_unresolved`)",
        f"- **Outcome Cutoff (UTC):** `{folio['outcome_cutoff_utc']}`",
        f"- **Engine Commit:** `{prov['engine_commit']}` (`dirty={prov['engine_dirty']}`)",
        "",
        "---",
        "",
        "## Layer 7 — Separate Provenance & Hour Ablation",
        "",
        "### Birth-Data Provenance (kept separate from textual witnesses)",
        "",
        f"- **Local birth input:** `{bp['birth_local']}` (`{bp['tz']}`, sex=`{bp['sex']}`, `hour_known_input={bp['hour_known_input']}`)",
        f"- **Source class:** `{bp['source_class']}`",
        f"- **Source note:** {bp['source_note'] or 'none'}",
        "",
        "### Classical Textual Witness Provenance (`《窮通寶鑑》`)",
        "",
        f"- **Slot:** `{tp['slot']}`",
        f"- **text_status:** `{tp['text_status']}` | **applicability_status:** `{tp['applicability_status']}` | **encoding_status:** `{tp['encoding_status']}` | **engine_eligible:** `{tp['engine_eligible']}`",
        f"- **Caveat:** {tp['caveats']}",
        "",
        "### `hour_known=true` vs. `hour_known=false` Side-by-Side",
        "",
        f"- **With hour (working 4-pillar chart):** `{ab['with_hour']['pillars'] if ab['with_hour'] else 'N/A'}`",
        f"- **Without hour (3-pillar baseline):** `{ab['without_hour']['pillars']}`",
        "",
    ]

    if ab["hour_ablation_diffs"]:
        lines.append("**Differences when the hour pillar is removed:**")
        lines.append("")
        for k, v in sorted(ab["hour_ablation_diffs"].items()):
            lines.append(f"- **`{k}`:** `{json.dumps(v, ensure_ascii=False)}`")
    else:
        lines.append("*No structural differences detected between 4-pillar and 3-pillar runs.*")

    lines.extend([
        "",
        "---",
        "",
        "## Layer 8 — Multi-School Structural Claim Ledger",
        "",
        "| Claim ID | School | Category | Summary | Gate / Status | Hour-Dep? | Scope |",
        "|---|---|---|---|---|---|---|",
    ])
    for c in folio["layer8_claim_ledger"]:
        lines.append(
            f"| `{c['claim_id']}` | {c['school']} | `{c['category']}` | "
            f"{str(c['summary']).replace('|', '/')} | `{c['gates_status']}` | "
            f"{'yes' if c['hour_dependent'] else 'no'} | `{c['permitted_scope']}` |"
        )

    atlas = folio["layer9_atlas_with_hour"] or folio["layer9_atlas_without_hour"]
    atlas_mode = "4-pillar (secondary hour)" if folio["layer9_atlas_with_hour"] else "3-pillar (hour unknown)"
    retro_n = sum(1 for r in atlas if r["window_class"] == "retrospective")
    active_n = sum(1 for r in atlas if r["window_class"] == "active_boundary")
    prosp_n = sum(1 for r in atlas if r["window_class"] == "prospective")
    quiet_n = sum(1 for r in atlas if r["quiet_window"])

    lines.extend([
        "",
        "---",
        "",
        f"## Layer 9 — Full `節`-to-`節` Atlas ({len(atlas)} Intervals, {atlas_mode})",
        "",
        f"- **Partition:** `{retro_n}` retrospective | `{active_n}` active_boundary | `{prosp_n}` prospective",
        f"- **Quiet / null windows (no active friction tokens or escalations):** `{quiet_n}` of `{len(atlas)}`",
        "- *Exact `節` timestamps are computed in UTC from `lunar_python` (converted from UTC+8 CST) and sampled at each interval midpoint.*",
        "",
        "| ID | `節` | Start (UTC) | End (UTC) | Class | Decade / Yr / Mo | Branch Combos | Stem Combos | Clashes / Harms / Destr / Punish | Escalations | Quiet? |",
        "|---|---|---|---|---|---|---|---|---|---|---|",
    ])
    for r in atlas:
        friction = _short_cell(r["clashes"] + r["harms"] + r["destructions"] + r["punishments"])
        lines.append(
            f"| `{r['relative_id']}` | {r['jie_name']} | `{r['start_utc'][:16]}` | `{r['end_utc'][:16]}` | "
            f"`{r['window_class']}` | `{r['decade_pillar']} / {r['annual_pillar']} / {r['monthly_pillar']}` | "
            f"{_short_cell(r['branch_combinations'])} | {_short_cell(r['stem_combinations'])} | "
            f"{friction} | {_short_cell(r['escalations'])} | {'yes' if r['quiet_window'] else 'no'} |"
        )

    batch = folio["layer10_decoy_batch"]
    lines.extend([
        "",
        "---",
        "",
        "## Layer 10 — Decoy Cohort, Blinding Note & Prospective Scorecard Template",
        "",
        f"- **Matched decoy batch size:** `{len(batch)}` charts (1 target + `{max(len(batch) - 1, 0)}` matched decoys; custodian key kept outside any masked LLM prompt).",
        "- **Masking caveat:** Raw sexagenary pillars still leak the 60-year cycle and famous charts can be recognized by LLMs; decoy batching is leakage reduction (`decoy_masked_retrospective`), NOT true amnesia.",
        "",
        "### Decoy Batch Preview (identity-stripped)",
        "",
        "| Code | Hour? | Natal Pillars | DM / Month | Formation | Escalations |",
        "|---|---|---|---|---|---|",
    ])
    for item in batch:
        pillars_s = " · ".join(item["natal_pillars"].values())
        lines.append(
            f"| `{item['chart_code']}` | {'yes' if item['hour_known'] else 'no'} | `{pillars_s}` | "
            f"`{item['day_master']} / {item['month_command']}` | `{item['formation_status']}` | "
            f"{_short_cell(item['escalations'])} |"
        )

    lines.extend([
        "",
        "### Prospective Window Scorecard Template (fill only after external timestamp & window close)",
        "",
        "| Relative ID | Window Class | Pre-Registered Structural Hypothesis | Documented Institutional Context | Observed Public Action (if any) | Score (`hit`/`null`/`contrary`/`indeterminate`) |",
        "|---|---|---|---|---|---|",
        "| `T12`–`T23` (`丁未` year) | `prospective` | *(freeze before `立春` 2027)* | *(keep separate)* | *(record post-window)* | *(pending)* |",
        "| `T24`–`T35` (`戊申` year) | `prospective` | *(freeze before `立春` 2028)* | *(keep separate)* | *(record post-window)* | *(pending)* |",
        "",
    ])
    if notes_md.strip():
        lines.extend(["---", "", notes_md.strip(), ""])
    return "\n".join(lines)


def seal_folio(
    folio: dict,
    sealed_parent: pathlib.Path,
    ledger_csv: pathlib.Path,
    *,
    preregistration: dict,
    notes_md: str = "",
) -> dict:
    """Optionally seal the folio immutably into `studies/sealed/` and append to hash-only ledger."""
    # Never place the custodian key inside the blinded analysis_input if masking is active.
    analysis_input = {k: v for k, v in folio.items() if k not in ("layer10_custodian_key",)}
    # Strip raw resolver field maps (`fm`) from sealed JSON to keep it compact and canonical.
    ab = dict(analysis_input["layer7_ablation"])
    if ab.get("with_hour"):
        ab["with_hour"] = {k: v for k, v in ab["with_hour"].items() if k != "fm"}
    ab["without_hour"] = {k: v for k, v in ab["without_hour"].items() if k != "fm"}
    analysis_input["layer7_ablation"] = ab

    md = render_folio_markdown(folio, notes_md=notes_md)
    seal_info = create_blind_seal(
        sealed_parent,
        preregistration=preregistration,
        analysis_input=analysis_input,
        prompt_text="Deterministic Layers 7-10 Da Vinci Folio (no LLM call)",
        blind_read_md=md,
        provenance=folio["provenance"],
        blindness_mode=folio["honesty_label"],
        outcome_cutoff=folio["outcome_cutoff_utc"][:10],
    )
    append_hash_ledger(pathlib.Path(seal_info["study_dir"]), ledger_csv)
    return seal_info
