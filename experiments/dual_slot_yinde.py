"""Dual-slot `pillarmind-yinde` prototype (Private Study only).

Fixes all P0/P1 findings from `audits/kimi_audit_pillarmind_study.md`:
  - Non-`engine_eligible` 調候 rows are strictly NON-OPERATIONAL (no correspondence
    remedy emitted, `schools_diverge = None`).
  - Safe hour-unknown handling (never indexes missing `"hour"` pillar).
  - Separates `day_master_self` from `other_visible` and `hidden` in raw stem presence.
  - Propagates `open_tie` and `candidate_follower` cleanly into `review_flag` and
    `verification_status`.
  - Season-appropriate caveats (summer vs. winter vs. transitional).
  - Guards missing/`None` `fuyi_el` before looking up `CORRESPONDENCE`.
"""
from __future__ import annotations

import json
import pathlib
import sys

STUDY_ROOT = pathlib.Path(__file__).resolve().parent.parent
if str(STUDY_ROOT) not in sys.path:
    sys.path.insert(0, str(STUDY_ROOT))

import study_env  # noqa: E402, F401
import yinde  # noqa: E402
from resolver.projection import project_v1  # noqa: E402
from tiaohou_table import (  # noqa: E402
    coverage_report,
    is_extreme_season,
    lookup_tiaohou,
    season_kind,
)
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


def _season_caveat(month_branch: str) -> str:
    kind = season_kind(month_branch)
    if kind == "summer":
        return "Numerical strength weights are heuristic; on hot/dry summer charts, check 燥土 (dry-earth) caveat before relying on Earth."
    if kind == "winter":
        return "Numerical strength weights are heuristic; on cold/damp winter charts, check whether warmth/Water drainage is required."
    return "Numerical strength weights are heuristic; check classical root, 透干, and qi-flow context."


def fixed_follower_gate(pillars: dict, hidden_stems: dict, verdict: str, tally: dict) -> dict:
    """Upstream fix preview for `yinde/follower.py`: hour-safe, rank by actual visible tally, leave ties open."""
    if verdict != "weak" or "day" not in pillars:
        return {"status": "not_triggered", "element": None}
    dm_element = STEM_ELEMENT[pillars["day"][0]]
    present_positions = [pos for pos in PILLAR_ORDER if pos in pillars]

    for pos in present_positions:
        if pos != "day" and is_support(dm_element, STEM_ELEMENT[pillars[pos][0]]):
            return {"status": "not_triggered", "element": None}
    for pos in present_positions:
        if is_support(dm_element, STEM_ELEMENT[MAIN_QI[pillars[pos][1]]]):
            return {"status": "not_triggered", "element": None}
    for pos in present_positions:
        branch = pillars[pos][1]
        for stem in hidden_stems.get(branch, []):
            if is_support(dm_element, STEM_ELEMENT[stem]):
                return {"status": "not_triggered", "element": None}

    dominant = [e for e in HONGFAN_ORDER if is_load(dm_element, e) and tally.get(e, 0) >= 3]
    if not dominant:
        return {"status": "not_triggered", "element": None}
    max_count = max(tally[e] for e in dominant)
    top = [e for e in dominant if tally[e] == max_count]
    if len(top) > 1:
        return {"status": "open_tie", "element": None, "tied_elements": top, "visible_tally": max_count}
    return {"status": "candidate_follower", "element": top[0], "visible_tally": max_count}


def raw_stem_presence(stem: str, pillars: dict, hidden_stems: dict) -> dict:
    """Report raw presence without treating Day Master self or blocked stems as fulfillment."""
    present_positions = [pos for pos in PILLAR_ORDER if pos in pillars]
    dm_self = ("day" in pillars and pillars["day"][0] == stem)
    other_visible = [pos for pos in present_positions if pos != "day" and pillars[pos][0] == stem]
    hidden = [pos for pos in present_positions if stem in hidden_stems.get(pillars[pos][1], [])]
    return {
        "stem": stem,
        "element": STEM_ELEMENT[stem],
        "day_master_self": dm_self,
        "other_visible": other_visible,
        "hidden": hidden,
        "absent_outside_dm": not other_visible and not hidden,
    }


def _correspondence_row(school: str, element_key: str, status: str, rationale: str, caveats: str) -> dict:
    row = CORRESPONDENCE[element_key]
    return {
        "school": school,
        "element": row["element"],
        "colors": row["colors"],
        "direction": row["direction"],
        "numbers": row["numbers"],
        "verification_status": status,
        "rationale": rationale,
        "caveats": caveats,
    }


def evaluate_dual_slot(field_map: dict, *, registry_override=None) -> dict:
    proj = project_v1(field_map)
    pillars = {pos: proj["pillars"][pos] for pos in PILLAR_ORDER if pos in proj["pillars"]}
    hidden = proj["hidden_stems"]
    dm_stem = pillars["day"][0]
    month_branch = pillars["month"][1]
    hour_known = "hour" in pillars

    # Slot 1 — 扶抑 (only run vendored yinde on complete 4-pillar charts; keep 3-pillar charts open).
    if hour_known:
        disp, trace, _ = yinde.run(proj)
        follower_check = fixed_follower_gate(pillars, hidden, disp["strength"]["verdict"], trace["tally"])
        fuyi_el = disp["yongshen"]["element"]
        upstream_rule = trace["steps"]["F"]

        # Reconcile upstream follower output with fixed gate status honestly.
        if follower_check["status"] == "open_tie":
            v_status = "open_tie_review"
            review = True
        elif follower_check["status"] == "candidate_follower":
            v_status = "candidate_follower_review"
            review = True
        elif upstream_rule == "D" and follower_check["status"] != "candidate_follower":
            v_status = "upstream_follower_mismatch_review"
            review = True
        elif disp["review_flag"]:
            v_status = "first_pass_review"
            review = True
        else:
            v_status = "verified_rule"
            review = False

        fuyi_slot = {
            "school": "扶抑 (yinde " + disp["rule_version"] + ")",
            "strength_heuristic": disp["strength"],
            "element": fuyi_el,
            "stem": disp["yongshen"]["stem"],
            "path": disp["yongshen"]["path"],
            "rule": upstream_rule,
            "follower_check_fixed": follower_check,
            "xiangshen_note": disp["xiangshen"],
            "review_flag": review,
            "verification_status": v_status,
            "caveats": _season_caveat(month_branch),
        }
    else:
        fuyi_el = None
        fuyi_slot = {
            "school": "扶抑 (hour unknown — open)",
            "strength_heuristic": None,
            "element": None,
            "stem": None,
            "path": None,
            "rule": None,
            "follower_check_fixed": {"status": "open_hour_unknown", "element": None},
            "xiangshen_note": None,
            "review_flag": True,
            "verification_status": "open_hour_unknown",
            "caveats": "Birth hour is unknown; 扶抑 strength and follower checks stay open.",
        }

    # Slot 2 — 調候 (evaluated independently on EVERY chart; non-eligible rows stay non-operational).
    th = registry_override[(dm_stem, month_branch)] if registry_override else lookup_tiaohou(dm_stem, month_branch)
    clause_summaries = [
        {
            "clause_id": c.clause_id,
            "kind": c.kind,
            "operator": c.operator,
            "condition_text": c.condition_text,
            "raw_stems": [
                {
                    **raw_stem_presence(s.stem, pillars, hidden),
                    "role": s.role,
                    "priority": s.priority,
                    "polarity": s.polarity,
                }
                for s in c.stems
            ],
        }
        for c in th.clauses
    ]
    tiaohou_slot = {
        "school": "調候 (《窮通寶鑑》 registry)",
        "day_stem": dm_stem,
        "month_branch": month_branch,
        "season_kind": season_kind(month_branch),
        "mandatory_climate_review": is_extreme_season(month_branch),
        "text_status": th.text_status,
        "applicability_status": th.applicability_status,
        "encoding_status": th.encoding_status,
        "engine_eligible": th.engine_eligible,
        "operational_note": (
            "eligible"
            if th.engine_eligible
            else "NON-OPERATIONAL: entry is not scan_double_checked + month_specific + reviewed_complete."
        ),
        "clauses_diagnostic": clause_summaries,
        "base_passage_diplomatic": th.base_passage_diplomatic,
        "variants_notes": th.variants_notes,
        "caveats": th.caveats,
    }

    # Remedies & tri-state school comparison: ONLY operational when eligible.
    remedies: list[dict] = []
    if fuyi_el is not None and fuyi_el in CORRESPONDENCE and fuyi_slot["verification_status"] == "verified_rule":
        remedies.append(
            _correspondence_row(
                school=f"扶抑 ({fuyi_slot['path']})",
                element_key=fuyi_el,
                status=fuyi_slot["verification_status"],
                rationale=f"yinde rule {fuyi_slot['rule']} picked {fuyi_el} (stem: {fuyi_slot['stem']})",
                caveats=fuyi_slot["caveats"],
            )
        )

    schools_diverge: bool | None = None
    if th.engine_eligible:
        primary_specs = [
            s for c in th.clauses if c.kind in ("ordered", "joint", "required") for s in c.stems if s.polarity in ("required", "preferred")
        ]
        if primary_specs:
            lead_spec = primary_specs[0]
            lead_el = STEM_ELEMENT[lead_spec.stem]
            if fuyi_el is not None:
                schools_diverge = (lead_el != fuyi_el)
            remedies.append(
                _correspondence_row(
                    school="調候 (verified primary)",
                    element_key=lead_el,
                    status="scan_double_checked",
                    rationale=f"Verified clause stem {lead_spec.stem} ({lead_el}) for {dm_stem} in {month_branch} month",
                    caveats=th.caveats,
                )
            )

    return {
        "hour_known": hour_known,
        "pillars": pillars,
        "fuyi_yongshen": fuyi_slot,
        "tiaohou_yongshen": tiaohou_slot,
        "schools_diverge": schools_diverge,
        "remedies": remedies,
        "disclaimer": SYMBOLIC_DISCLAIMER,
    }


if __name__ == "__main__":
    print(json.dumps(coverage_report(), indent=2))
