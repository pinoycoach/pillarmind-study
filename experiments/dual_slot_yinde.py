"""Dual-slot `pillarmind-yinde` prototype (Private Study only).

Implements Kimi 3.1 Pro's architectural recommendation from
`audits/kimi_yinde_correspondence_review.md`:
  - Slot 1 (`fuyi_yongshen`): `扶抑` via `yinde` + fixed `follower_gate` dominance/tie check.
  - Slot 2 (`tiaohou_yongshen`): `調候` evaluated independently on EVERY chart from
    `tiaohou_table.py`, preserving exact stem priority and checking visible/hidden/absent status.
  - `remedies`: separate school-labeled symbolic Five-Element correspondences (NOT a single
    collapsed row, and explicitly marked as traditional symbolic correspondences).
"""
from __future__ import annotations

import datetime as dt
import json
import pathlib
import sys

STUDY_ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(STUDY_ROOT))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

import study_env  # noqa: E402, F401
import yinde  # noqa: E402
from resolver import resolve_chart  # noqa: E402
from resolver.projection import project_v1  # noqa: E402
from tiaohou_table import coverage_report, is_extreme_season, lookup_tiaohou  # noqa: E402
from yinde.tables import (  # noqa: E402
    CORRESPONDENCE,
    HONGFAN_ORDER,
    MAIN_QI,
    PILLAR_ORDER,
    STEM_ELEMENT,
    is_load,
    is_support,
)

SYMBOLIC_DISCLAIMER = (
    "Traditional symbolic Five-Element correspondences (五行取象 / 河圖 pairs); modern colour nuances "
    "are editorial mappings. Not medical, financial, or efficacy claims."
)


def fixed_follower_gate(pillars: dict, hidden_stems: dict, verdict: str, tally: dict) -> dict:
    """Upstream fix preview for `yinde/follower.py`: rank by actual count, leave ties open."""
    if verdict != "weak":
        return {"status": "not_triggered", "element": None}
    dm_element = STEM_ELEMENT[pillars["day"][0]]
    for name in PILLAR_ORDER:
        if name != "day" and is_support(dm_element, STEM_ELEMENT[pillars[name][0]]):
            return {"status": "not_triggered", "element": None}
    for name in PILLAR_ORDER:
        if is_support(dm_element, STEM_ELEMENT[MAIN_QI[pillars[name][1]]]):
            return {"status": "not_triggered", "element": None}
    for stems in hidden_stems.values():
        for stem in stems:
            if is_support(dm_element, STEM_ELEMENT[stem]):
                return {"status": "not_triggered", "element": None}
    dominant = [e for e in HONGFAN_ORDER if is_load(dm_element, e) and tally[e] >= 3]
    if not dominant:
        return {"status": "not_triggered", "element": None}
    max_count = max(tally[e] for e in dominant)
    top = [e for e in dominant if tally[e] == max_count]
    if len(top) > 1:
        return {"status": "open_tie", "element": None, "tied_elements": top, "count": max_count}
    return {"status": "candidate_follower", "element": top[0], "count": max_count}


def _stem_presence(stem: str, pillars: dict, hidden_stems: dict) -> str:
    visible = [pos for pos in PILLAR_ORDER if pillars[pos][0] == stem]
    hidden = [pos for pos in PILLAR_ORDER if stem in hidden_stems.get(pillars[pos][1], [])]
    if visible and hidden:
        return f"visible ({','.join(visible)}) + hidden ({','.join(hidden)})"
    if visible:
        return f"visible ({','.join(visible)})"
    if hidden:
        return f"hidden only ({','.join(hidden)})"
    return "absent"


def _correspondence_row(school: str, element_key: str, verification_status: str, rationale: str, caveats: str) -> dict:
    row = CORRESPONDENCE[element_key]
    return {
        "school": school,
        "element": row["element"],
        "colors": row["colors"],
        "direction": row["direction"],
        "numbers": row["numbers"],
        "verification_status": verification_status,
        "rationale": rationale,
        "caveats": caveats,
    }


def evaluate_dual_slot(field_map: dict) -> dict:
    proj = project_v1(field_map)
    disp, trace, _ = yinde.run(proj)
    pillars = {pos: proj["pillars"][pos] for pos in PILLAR_ORDER if pos in proj["pillars"]}
    hidden = proj["hidden_stems"]
    dm_stem = pillars["day"][0]
    month_branch = pillars["month"][1]

    # Slot 1 — 扶抑 (existing yinde + fixed follower dominance/tie check).
    follower_check = fixed_follower_gate(
        pillars, hidden, disp["strength"]["verdict"], trace["tally"]
    )
    fuyi_el = disp["yongshen"]["element"]
    fuyi_slot = {
        "school": "扶抑 (yinde " + disp["rule_version"] + ")",
        "strength_heuristic": disp["strength"],
        "element": fuyi_el,
        "stem": disp["yongshen"]["stem"],
        "path": disp["yongshen"]["path"],
        "rule": trace["steps"]["F"],
        "follower_check_fixed": follower_check,
        "xiangshen_note": disp["xiangshen"],
        "review_flag": bool(disp["review_flag"] or follower_check["status"] == "open_tie"),
        "verification_status": "verified_rule" if not disp["review_flag"] else "first_pass_review",
        "caveats": "Numerical strength weights are heuristic; dry-earth caveat applies on hot/dry summer charts."
        if is_extreme_season(month_branch)
        else "Numerical strength weights are heuristic; check classical root/flow context.",
    }

    # Slot 2 — 調候 (evaluated independently on EVERY chart, preserving exact stem order).
    th = lookup_tiaohou(dm_stem, month_branch)
    extreme = is_extreme_season(month_branch)
    stem_status = [
        {"stem": s, "element": STEM_ELEMENT[s], "presence": _stem_presence(s, pillars, hidden)}
        for s in th.primary_stems
    ]
    tiaohou_slot = {
        "school": "調候 (《窮通寶鑑》 registry)",
        "day_stem": dm_stem,
        "month_branch": month_branch,
        "mandatory_climate_review": extreme,
        "verification_status": th.verification_status,
        "primary_stems_ordered": stem_status,
        "quote": th.quote,
        "source": th.source,
        "caveats": th.caveats,
    }

    # Separate school-labeled symbolic correspondence rows (never collapsed into one).
    remedies = [
        _correspondence_row(
            school=f"扶抑 ({fuyi_slot['path']})",
            element_key=fuyi_el,
            verification_status=fuyi_slot["verification_status"],
            rationale=f"yinde rule {fuyi_slot['rule']} picked {fuyi_el} (stem: {fuyi_slot['stem']})",
            caveats=fuyi_slot["caveats"],
        )
    ]
    if th.primary_stems:
        lead_stem = th.primary_stems[0]
        lead_el = STEM_ELEMENT[lead_stem]
        remedies.append(
            _correspondence_row(
                school="調候 (primary stem)",
                element_key=lead_el,
                verification_status=th.verification_status,
                rationale=f"Exact priority stem {lead_stem} ({lead_el}) for {dm_stem} in {month_branch} month",
                caveats=th.caveats,
            )
        )

    conflict = bool(th.primary_stems and STEM_ELEMENT[th.primary_stems[0]] != fuyi_el)
    return {
        "chart_id": proj["chart_id"],
        "pillars": pillars,
        "fuyi_yongshen": fuyi_slot,
        "tiaohou_yongshen": tiaohou_slot,
        "schools_diverge": conflict,
        "remedies": remedies,
        "disclaimer": SYMBOLIC_DISCLAIMER,
    }


def _smoke_test() -> None:
    print("Tiaohou registry coverage:", json.dumps(coverage_report()))
    samples = [
        ("digong (golden)", dt.datetime(1945, 3, 28, 2, 20), "Maasin", "male"),
        ("study-1969", dt.datetime(1969, 7, 5, 9, 32), "Manila", "male"),
    ]
    for label, birth, city, sex in samples:
        print(f"\n=== {label} ===")
        out = evaluate_dual_slot(resolve_chart(birth, city, sex, hour_known=True))
        print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    _smoke_test()
