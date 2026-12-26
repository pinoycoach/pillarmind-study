"""120-slot 《窮通寶鑑》 調候 registry for PillarMind Private Study.

Keeps verified primary specimens strictly separate from candidate entries awaiting
edition verification and unpopulated `"not_evaluated"` slots so no unverified
row can masquerade as a verified classical quotation.
"""
from __future__ import annotations

from dataclasses import dataclass

STEMS = "甲乙丙丁戊己庚辛壬癸"
BRANCHES = "子丑寅卯辰巳午未申酉戌亥"
EXTREME_SEASONS = set("巳午未亥子丑")


@dataclass(frozen=True)
class TiaohouEntry:
    day_stem: str
    month_branch: str
    verification_status: str  # "verified_primary" | "candidate_to_verify" | "not_evaluated"
    primary_stems: tuple[str, ...] = ()
    quote: str | None = None
    source: str | None = None
    caveats: str = ""


# Verified primary entries copied verbatim from vendored `yinde/tables.py` (commit d7fff7d).
# Candidate entries are explicitly marked "candidate_to_verify" until checked against an edition scan.
_SEED_ENTRIES: list[TiaohouEntry] = [
    TiaohouEntry(
        day_stem="甲",
        month_branch="酉",
        verification_status="verified_primary",
        primary_stems=("丁", "丙", "庚"),
        quote="八月甲木：木囚金旺。丁火為先，次用丙火，庚金再次。",
        source="《窮通寶鑑》八月甲木 (yinde/tables.py C4)",
        caveats="Preserve exact stem order: 丁 first, then 丙, then 庚.",
    ),
    TiaohouEntry(
        day_stem="甲",
        month_branch="申",
        verification_status="verified_primary",
        primary_stems=("丁", "庚"),
        quote="三秋甲木：木性枯藁，金土乘旺，先丁後庚。",
        source="《窮通寶鑑》三秋甲木 seasonal row (yinde/tables.py C4)",
        caveats="Seasonal fallback row; check month-specific 申 edition text before public promotion.",
    ),
    TiaohouEntry(
        day_stem="甲",
        month_branch="戌",
        verification_status="verified_primary",
        primary_stems=("丁", "庚"),
        quote="三秋甲木：木性枯藁，金土乘旺，先丁後庚。",
        source="《窮通寶鑑》三秋甲木 seasonal row (yinde/tables.py C4)",
        caveats="Seasonal fallback row; check month-specific 戌 edition text before public promotion.",
    ),
    # Key Private Study candidates — NOT YET EDITION-VERIFIED.
    TiaohouEntry(
        day_stem="辛",
        month_branch="午",
        verification_status="candidate_to_verify",
        primary_stems=("壬", "己", "癸"),
        quote=None,
        source="《窮通寶鑑》五月辛金 (candidate summary — edition check owed)",
        caveats="Memory summary only: 壬 cools/moistens Fire, 己 supports Metal; 癸 weaker substitute if 壬 absent. Verify exact order and wording against a primary scan.",
    ),
    TiaohouEntry(
        day_stem="丁",
        month_branch="子",
        verification_status="candidate_to_verify",
        primary_stems=("甲", "庚"),
        quote=None,
        source="《窮通寶鑑》十一月丁火 (candidate summary — edition check owed)",
        caveats="Verify exact primary stems and dry/damp counterweights against a primary scan.",
    ),
    TiaohouEntry(
        day_stem="辛",
        month_branch="寅",
        verification_status="candidate_to_verify",
        primary_stems=("己", "壬"),
        quote=None,
        source="《窮通寶鑑》正月辛金 (candidate summary — edition check owed)",
        caveats="Early-spring Wood rising: check whether 己 or 壬 leads in the target edition.",
    ),
    TiaohouEntry(
        day_stem="己",
        month_branch="午",
        verification_status="candidate_to_verify",
        primary_stems=("壬", "丙"),
        quote=None,
        source="《窮通寶鑑》五月己土 (candidate summary — edition check owed)",
        caveats="Summer dry-earth balance: verify primary order against a primary scan.",
    ),
    TiaohouEntry(
        day_stem="丙",
        month_branch="卯",
        verification_status="candidate_to_verify",
        primary_stems=("壬", "己"),
        quote=None,
        source="《窮通寶鑑》二月丙火 (candidate summary — edition check owed)",
        caveats="Verify exact stem order and conditions against a primary scan.",
    ),
]

_SEED_MAP = {(e.day_stem, e.month_branch): e for e in _SEED_ENTRIES}

TIAOHOU_120: dict[tuple[str, str], TiaohouEntry] = {
    (stem, branch): _SEED_MAP.get(
        (stem, branch),
        TiaohouEntry(
            day_stem=stem,
            month_branch=branch,
            verification_status="not_evaluated",
            caveats="Not yet sourced from a verified 《窮通寶鑑》 edition.",
        ),
    )
    for stem in STEMS
    for branch in BRANCHES
}


def is_extreme_season(month_branch: str) -> bool:
    return month_branch in EXTREME_SEASONS


def lookup_tiaohou(day_stem: str, month_branch: str) -> TiaohouEntry:
    return TIAOHOU_120[(day_stem, month_branch)]


def coverage_report() -> dict:
    counts = {"verified_primary": 0, "candidate_to_verify": 0, "not_evaluated": 0}
    for entry in TIAOHOU_120.values():
        counts[entry.verification_status] += 1
    return {"total_slots": len(TIAOHOU_120), **counts}
