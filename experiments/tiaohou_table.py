"""120-slot 《窮通寶鑑》 調候 registry (3-axis Witness / Clause schema).

Strict evidentiary separation:
  - `text_status`:          unsourced | secondary_transcribed | scan_transcribed | scan_double_checked | variants_unresolved
  - `applicability_status`: month_specific | seasonal_context_only | applicability_unresolved
  - `encoding_status`:      unencoded | draft | reviewed_complete | reviewed_incomplete

`engine_eligible` is strictly DERIVED — True ONLY when:
  - `text_status == "scan_double_checked"`
  - `applicability_status == "month_specific"`
  - `encoding_status == "reviewed_complete"`
  - `bool(clauses)` is True

Non-eligible entries remain NON-OPERATIONAL in `dual_slot_yinde.py`: they never emit
correspondence remedies or school-divergence claims.
"""
from __future__ import annotations

import json
import pathlib
import types
from dataclasses import dataclass

STUDY_ROOT = pathlib.Path(__file__).resolve().parent.parent
FROZEN_PASSAGES_JSON = STUDY_ROOT / "sources" / "qiongtong_baojian_wikisource" / "qiongtong_120_passages.json"
DRAFT_CLAUSES_JSON = STUDY_ROOT / "sources" / "qiongtong_baojian_wikisource" / "qiongtong_120_clauses_draft.json"

STEMS = "甲乙丙丁戊己庚辛壬癸"
BRANCHES = "子丑寅卯辰巳午未申酉戌亥"
SUMMER_BRANCHES = set("巳午未")
WINTER_BRANCHES = set("亥子丑")

VALID_TEXT_STATUS = frozenset({
    "unsourced",
    "secondary_transcribed",
    "scan_transcribed",
    "scan_double_checked",
    "variants_unresolved",
})
VALID_APPLICABILITY_STATUS = frozenset({
    "month_specific",
    "seasonal_context_only",
    "applicability_unresolved",
})
VALID_ENCODING_STATUS = frozenset({
    "unencoded",
    "draft",
    "reviewed_complete",
    "reviewed_incomplete",
})
VALID_CLAUSE_KINDS = frozenset({
    "ordered",
    "joint",
    "fallback",
    "conditional",
    "required",
    "prohibited",
    "blocking",
    "observation",
})
VALID_ROLES = frozenset({"主", "佐", "fallback", "忌", "blocker", "unspecified"})
VALID_PRESENCE = frozenset({"透干", "出干", "藏支", "通根", "支見", "any", "unspecified"})
VALID_POLARITY = frozenset({"required", "preferred", "fallback", "prohibited", "blocking"})


@dataclass(frozen=True)
class Witness:
    witness_id: str
    work_title: str
    attribution_layer: str  # "原文" | "commentary" | "editorial_table" | "code_table"
    source_type: str        # "scan" | "printed_edition" | "website" | "code_table"
    locator: str = ""
    edition_title: str = ""
    url: str = ""
    accessed_at: str = ""
    local_scan_path: str = ""
    scan_sha256: str = ""


@dataclass(frozen=True)
class StemSpec:
    stem: str
    role: str = "unspecified"
    priority: int | None = None
    presence: str = "unspecified"
    polarity: str = "preferred"


@dataclass(frozen=True)
class Clause:
    clause_id: str
    kind: str
    operator: str  # "SEQUENCE" | "AND" | "OR" | "NOT_APPLICABLE"
    stems: tuple[StemSpec, ...] = ()
    condition_text: str = ""
    fallback_clause_id: str = ""
    consequence_text: str = ""


@dataclass(frozen=True)
class TiaohouEntry:
    day_stem: str
    month_branch: str
    text_status: str
    applicability_status: str
    encoding_status: str
    witnesses: tuple[Witness, ...] = ()
    base_passage_diplomatic: str | None = None
    variants_notes: str = ""
    clauses: tuple[Clause, ...] = ()
    caveats: str = ""

    @property
    def engine_eligible(self) -> bool:
        return (
            self.text_status == "scan_double_checked"
            and self.applicability_status == "month_specific"
            and self.encoding_status == "reviewed_complete"
            and bool(self.clauses)
        )


_YINDE_WITNESS = Witness(
    witness_id="yinde-d7fff7d-c4",
    work_title="《窮通寶鑑》 (via vendored yinde/tables.py C4)",
    attribution_layer="code_table",
    source_type="code_table",
    locator="yinde/tables.py TIAOHOU_MONTH / TIAOHOU_SEASONAL",
    edition_title="pinoycoach/pillarmind-yinde commit d7fff7d",
    url="https://zh.wikisource.org/wiki/窮通寶鑑",
)

# Seed rows honestly classified under the 3-axis schema (0 engine_eligible until scan double-checked).
_SEED_LIST: list[TiaohouEntry] = [
    TiaohouEntry(
        day_stem="甲",
        month_branch="酉",
        text_status="secondary_transcribed",
        applicability_status="month_specific",
        encoding_status="draft",
        witnesses=(_YINDE_WITNESS,),
        base_passage_diplomatic="八月甲木：木囚金旺。丁火為先，次用丙火，庚金再次。",
        clauses=(
            Clause(
                clause_id="jia-you-1",
                kind="ordered",
                operator="SEQUENCE",
                stems=(
                    StemSpec("丁", role="主", priority=1, presence="unspecified", polarity="preferred"),
                    StemSpec("丙", role="佐", priority=2, presence="unspecified", polarity="fallback"),
                    StemSpec("庚", role="佐", priority=3, presence="unspecified", polarity="preferred"),
                ),
                condition_text="Check full continuation on scan for 丁庚/丙庚 conditions, 癸 interference, and 透/藏 rules.",
            ),
        ),
        caveats="Copied from secondary software table (yinde C4); scan double-check and full passage continuation still owed.",
    ),
    TiaohouEntry(
        day_stem="甲",
        month_branch="申",
        text_status="secondary_transcribed",
        applicability_status="seasonal_context_only",
        encoding_status="draft",
        witnesses=(_YINDE_WITNESS,),
        base_passage_diplomatic="三秋甲木：木性枯藁，金土乘旺，先丁後庚。",
        clauses=(
            Clause(
                clause_id="jia-shen-season",
                kind="ordered",
                operator="SEQUENCE",
                stems=(
                    StemSpec("丁", role="主", priority=1, presence="unspecified", polarity="preferred"),
                    StemSpec("庚", role="佐", priority=2, presence="unspecified", polarity="preferred"),
                ),
                condition_text="Seasonal 三秋 summary only; month-specific 七月甲木 passage still owed.",
            ),
        ),
        caveats="Seasonal context only, NOT a verified month-specific 申 rule.",
    ),
    TiaohouEntry(
        day_stem="甲",
        month_branch="戌",
        text_status="secondary_transcribed",
        applicability_status="seasonal_context_only",
        encoding_status="draft",
        witnesses=(_YINDE_WITNESS,),
        base_passage_diplomatic="三秋甲木：木性枯藁，金土乘旺，先丁後庚。",
        clauses=(
            Clause(
                clause_id="jia-xu-season",
                kind="ordered",
                operator="SEQUENCE",
                stems=(
                    StemSpec("丁", role="主", priority=1, presence="unspecified", polarity="preferred"),
                    StemSpec("庚", role="佐", priority=2, presence="unspecified", polarity="preferred"),
                ),
                condition_text="Seasonal 三秋 summary only; month-specific 九月甲木 passage still owed.",
            ),
        ),
        caveats="Seasonal context only, NOT a verified month-specific 戌 rule.",
    ),
    TiaohouEntry(
        day_stem="辛",
        month_branch="午",
        text_status="unsourced",
        applicability_status="month_specific",
        encoding_status="draft",
        clauses=(
            Clause(
                clause_id="xin-wu-joint",
                kind="joint",
                operator="AND",
                stems=(
                    StemSpec("壬", role="主", priority=1, presence="unspecified", polarity="required"),
                    StemSpec("己", role="主", priority=1, presence="unspecified", polarity="required"),
                ),
                condition_text="Check scan for relational joint use (壬, 己) — commonly summarized as 己無壬不濕，辛無己不生.",
                fallback_clause_id="xin-wu-fallback",
            ),
            Clause(
                clause_id="xin-wu-fallback",
                kind="fallback",
                operator="OR",
                stems=(
                    StemSpec("癸", role="fallback", priority=2, presence="unspecified", polarity="fallback"),
                ),
                condition_text="Fallback when 壬 is absent (verify exact wording and comparative force against scan).",
            ),
        ),
        caveats="Unsourced memory draft only; non-operational until scan double-checked.",
    ),
    TiaohouEntry(
        day_stem="丁",
        month_branch="子",
        text_status="unsourced",
        applicability_status="month_specific",
        encoding_status="draft",
        clauses=(
            Clause(
                clause_id="ding-zi-rel",
                kind="joint",
                operator="AND",
                stems=(
                    StemSpec("甲", role="主", priority=1, presence="unspecified", polarity="required"),
                    StemSpec("庚", role="佐", priority=2, presence="unspecified", polarity="preferred"),
                ),
                condition_text="Check scan for 甲為尊、庚為佐 (劈甲引丁) and conditional 戊/癸 notes.",
            ),
        ),
        caveats="Unsourced memory draft only; non-operational until scan double-checked.",
    ),
    TiaohouEntry(
        day_stem="辛",
        month_branch="寅",
        text_status="unsourced",
        applicability_status="month_specific",
        encoding_status="draft",
        clauses=(
            Clause(
                clause_id="xin-yin-rel",
                kind="joint",
                operator="AND",
                stems=(
                    StemSpec("己", role="主", priority=1, presence="unspecified", polarity="preferred"),
                    StemSpec("壬", role="主", priority=1, presence="unspecified", polarity="preferred"),
                ),
                condition_text="Check scan for 己壬並用 roles and whether 庚 is added as assistance.",
            ),
        ),
        caveats="Unsourced memory draft only; non-operational until scan double-checked.",
    ),
    TiaohouEntry(
        day_stem="己",
        month_branch="午",
        text_status="secondary_transcribed",
        applicability_status="seasonal_context_only",
        encoding_status="draft",
        clauses=(
            Clause(
                clause_id="ji-wu-ord",
                kind="ordered",
                operator="SEQUENCE",
                stems=(
                    StemSpec("癸", role="主", priority=1, presence="unspecified", polarity="preferred"),
                    StemSpec("丙", role="佐", priority=2, presence="unspecified", polarity="preferred"),
                ),
                condition_text="Resolved from frozen Wikisource 三夏己土: 取癸为要，次用丙火 (printed-scan check still owed).",
            ),
            Clause(
                clause_id="ji-wu-proh-wu",
                kind="prohibited",
                operator="NOT_APPLICABLE",
                stems=(
                    StemSpec("戊", role="忌", priority=None, presence="unspecified", polarity="prohibited"),
                ),
                condition_text="卻忌戊癸化合 (verify conditional scope on scan).",
            ),
        ),
        variants_notes="RESOLVED vs. earlier memory draft: earlier note listed (壬, 丙); frozen Wikisource rev 2294674 reads 取癸为要，次用丙火 (癸, 丙). Printed-scan double-check still owed.",
        caveats="Draft from frozen Chinese Wikisource 三夏己土 seasonal passage; printed-scan double-check still owed.",
    ),
    TiaohouEntry(
        day_stem="丙",
        month_branch="卯",
        text_status="unsourced",
        applicability_status="month_specific",
        encoding_status="draft",
        clauses=(
            Clause(
                clause_id="bing-mao-draft",
                kind="conditional",
                operator="NOT_APPLICABLE",
                stems=(
                    StemSpec("壬", role="主", priority=1, presence="unspecified", polarity="preferred"),
                ),
                condition_text="Check scan for full prose (水多用戊制, 身弱用印化, and whether 己 appears).",
            ),
        ),
        caveats="Unsourced memory draft only; non-operational until scan double-checked.",
    ),
]


def _load_frozen_passages() -> tuple[dict, dict, dict]:
    if not FROZEN_PASSAGES_JSON.is_file():
        return {}, {}, {}
    data = json.loads(FROZEN_PASSAGES_JSON.read_text(encoding="utf-8"))
    drafts: dict = {}
    if DRAFT_CLAUSES_JSON.is_file():
        drafts = json.loads(DRAFT_CLAUSES_JSON.read_text(encoding="utf-8")).get("clauses", {})
    return data, data.get("passages", {}), drafts


def _deserialize_clauses(raw_list: list[dict]) -> tuple[Clause, ...]:
    out: list[Clause] = []
    for c in raw_list:
        stems = tuple(
            StemSpec(
                stem=s["stem"],
                role=s.get("role", "unspecified"),
                priority=s.get("priority"),
                presence=s.get("presence", "unspecified"),
                polarity=s.get("polarity", "preferred"),
            )
            for s in c.get("stems", [])
        )
        out.append(
            Clause(
                clause_id=c["clause_id"],
                kind=c["kind"],
                operator=c["operator"],
                stems=stems,
                condition_text=c.get("condition_text", ""),
                fallback_clause_id=c.get("fallback_clause_id", ""),
                consequence_text=c.get("consequence_text", ""),
            )
        )
    return tuple(out)


def _build_registry(seeds: list[TiaohouEntry]) -> types.MappingProxyType:
    seed_map: dict[tuple[str, str], TiaohouEntry] = {}
    for entry in seeds:
        key = (entry.day_stem, entry.month_branch)
        if key in seed_map:
            raise ValueError(f"Duplicate seed entry for {key}")
        seed_map[key] = entry

    meta, passages, drafts = _load_frozen_passages()
    wiki_witness = (
        Witness(
            witness_id=f"zh-wikisource-rev-{meta.get('revid', 'unknown')}",
            work_title="《穷通宝鉴》 (Chinese Wikisource digital witness)",
            attribution_layer="editorial_table",
            source_type="website",
            locator=f"revid={meta.get('revid', '')}",
            edition_title="Chinese Wikisource (simplified script)",
            url=meta.get("oldid_url", ""),
            local_scan_path="sources/qiongtong_baojian_wikisource/穷通宝鉴.wiki.txt",
            scan_sha256=meta.get("witness_sha256", ""),
        )
        if meta
        else None
    )

    raw: dict[tuple[str, str], TiaohouEntry] = {}
    for stem in STEMS:
        for branch in BRANCHES:
            pkey = f"{stem}_{branch}"
            p = passages.get(pkey)
            seed = seed_map.get((stem, branch))
            if p and p.get("diplomatic_text") and wiki_witness:
                if seed and seed.clauses:
                    clauses = seed.clauses
                    enc_status = seed.encoding_status
                elif drafts.get(pkey):
                    clauses = _deserialize_clauses(drafts[pkey])
                    enc_status = "draft"
                else:
                    clauses = ()
                    enc_status = "unencoded"
                resolved_text_status = (
                    seed.text_status
                    if seed and seed.text_status == "scan_double_checked"
                    else "secondary_transcribed"
                )
                raw[(stem, branch)] = TiaohouEntry(
                    day_stem=stem,
                    month_branch=branch,
                    text_status=resolved_text_status,
                    applicability_status=p["applicability_status"],
                    encoding_status=enc_status,
                    witnesses=(wiki_witness, *(seed.witnesses if seed else ())),
                    base_passage_diplomatic=p["diplomatic_text"],
                    variants_notes=(seed.variants_notes if seed else ""),
                    clauses=clauses,
                    caveats=(
                        seed.caveats
                        if seed
                        else "Frozen from Chinese Wikisource digital witness with draft clause extraction; printed-scan double-check and manual clause review still owed."
                    ),
                )
            else:
                raw[(stem, branch)] = seed or TiaohouEntry(
                    day_stem=stem,
                    month_branch=branch,
                    text_status="unsourced",
                    applicability_status="applicability_unresolved",
                    encoding_status="unencoded",
                    caveats="Missing in frozen Chinese Wikisource witness (and not found in ctext); needs printed edition scan.",
                )
    return types.MappingProxyType(raw)


TIAOHOU_120 = _build_registry(_SEED_LIST)


def validate_registry(registry=TIAOHOU_120) -> list[str]:
    """Validate structural invariants of the 120-slot registry. Returns list of errors."""
    errors: list[str] = []
    if len(registry) != 120:
        errors.append(f"Expected 120 slots, got {len(registry)}")
    for (stem, branch), entry in registry.items():
        if stem not in STEMS or branch not in BRANCHES:
            errors.append(f"Invalid key ({stem}, {branch})")
        if entry.day_stem != stem or entry.month_branch != branch:
            errors.append(f"Key/entry mismatch for ({stem}, {branch})")
        if entry.text_status not in VALID_TEXT_STATUS:
            errors.append(f"Invalid text_status {entry.text_status!r} for ({stem}, {branch})")
        if entry.applicability_status not in VALID_APPLICABILITY_STATUS:
            errors.append(f"Invalid applicability_status {entry.applicability_status!r} for ({stem}, {branch})")
        if entry.encoding_status not in VALID_ENCODING_STATUS:
            errors.append(f"Invalid encoding_status {entry.encoding_status!r} for ({stem}, {branch})")
        if entry.engine_eligible:
            if not entry.base_passage_diplomatic or not entry.witnesses:
                errors.append(f"engine_eligible entry ({stem}, {branch}) missing diplomatic text or witness")
            if not any(
                w.scan_sha256
                and w.source_type in ("scan", "printed_edition")
                and "wikisource" not in w.edition_title.lower()
                for w in entry.witnesses
            ):
                errors.append(f"engine_eligible entry ({stem}, {branch}) missing printed-edition scan_sha256")
        for clause in entry.clauses:
            if clause.kind not in VALID_CLAUSE_KINDS:
                errors.append(f"Invalid clause kind {clause.kind!r} in ({stem}, {branch})")
            for spec in clause.stems:
                if spec.stem not in STEMS:
                    errors.append(f"Invalid stem {spec.stem!r} in clause {clause.clause_id}")
                if spec.role not in VALID_ROLES:
                    errors.append(f"Invalid role {spec.role!r} in clause {clause.clause_id}")
                if spec.presence not in VALID_PRESENCE:
                    errors.append(f"Invalid presence {spec.presence!r} in clause {clause.clause_id}")
                if spec.polarity not in VALID_POLARITY:
                    errors.append(f"Invalid polarity {spec.polarity!r} in clause {clause.clause_id}")
    return errors


def season_kind(month_branch: str) -> str:
    if month_branch in SUMMER_BRANCHES:
        return "summer"
    if month_branch in WINTER_BRANCHES:
        return "winter"
    return "transitional"


def is_extreme_season(month_branch: str) -> bool:
    return month_branch in SUMMER_BRANCHES or month_branch in WINTER_BRANCHES


def lookup_tiaohou(day_stem: str, month_branch: str) -> TiaohouEntry:
    return TIAOHOU_120[(day_stem, month_branch)]


def coverage_report(registry=TIAOHOU_120) -> dict:
    text_counts = {k: 0 for k in sorted(VALID_TEXT_STATUS)}
    app_counts = {k: 0 for k in sorted(VALID_APPLICABILITY_STATUS)}
    enc_counts = {k: 0 for k in sorted(VALID_ENCODING_STATUS)}
    eligible = 0
    for entry in registry.values():
        text_counts[entry.text_status] += 1
        app_counts[entry.applicability_status] += 1
        enc_counts[entry.encoding_status] += 1
        if entry.engine_eligible:
            eligible += 1
    return {
        "total_slots": len(registry),
        "engine_eligible": eligible,
        "text_status": text_counts,
        "applicability_status": app_counts,
        "encoding_status": enc_counts,
    }
