"""Deterministically encode structured DRAFT Clause objects for all frozen 《穷通宝鉴》 passages.

Rules:
  - Every generated clause stays `encoding_status="draft"` (never `reviewed_complete`).
  - Matches classical opening patterns only:
      * 先[取用]?X[，,、]?[后後次][取用]?Y  -> ordered (SEQUENCE)
      * X[、,与與]?Y[并並兼][用取]           -> joint (AND)
      * [专耑][取用]X                        -> required (AND)
      * 取X为要/尊/主，次用Y                 -> ordered (SEQUENCE)
      * 无X[，,]?Y亦?可用                    -> fallback (OR)
      * 忌X / 怕X                            -> prohibited (NOT_APPLICABLE)
  - Preserves the exact opening sentence snippet as `condition_text` for human review.
"""
from __future__ import annotations

import json
import pathlib
import re

STUDY_ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC_DIR = STUDY_ROOT / "sources" / "qiongtong_baojian_wikisource"
PASSAGES_JSON = SRC_DIR / "qiongtong_120_passages.json"
OUT_JSON = SRC_DIR / "qiongtong_120_clauses_draft.json"

STEMS = "甲乙丙丁戊己庚辛壬癸"
S = f"[{STEMS}]"

RE_ORDERED = re.compile(rf"先[取用]?({S})[木火土金水]?[，,、\s]*(?:[后後次][取用]?|再[取用]?)[是之]?({S})")
RE_ORDERED_ALT = re.compile(rf"取({S})[木火土金水]?[为為](?:要|尊|主|先)[，,、\s]*(?:次[取用]?|再[取用]?|佐之?)({S})")
RE_ORDERED_FIRST = re.compile(rf"({S})[木火土金水]?[为為](?:先|尊|主)[，,、\s]*(?:次[取用]?|后[取用]?|後[取用]?|)?({S})[木火土金水]?(?:次之|为佐|為佐|佐之)?")
RE_JOINT = re.compile(rf"({S})[、，,与與和及]?({S})[木火土金水]?[三]?[者]?[并並兼皆][用取]")
RE_JOINT_3 = re.compile(rf"({S})[、，,]({S})[、，,]({S})[、，,]?(?:三者)?[并並兼皆][用取]")
RE_SOLE = re.compile(rf"[专耑专][取用](?:一点|一)?({S})")
RE_FALLBACK = re.compile(rf"[无無]({S})[，,、]?({S})(?:亦?可用|可论|姑用|次之)")
RE_PROHIBIT = re.compile(rf"(?:最?忌|切忌|最怕|怕见|忌见)({S})")


def first_sentences(text: str, limit: int = 160) -> str:
    flat = re.sub(r"\s+", " ", text).strip()
    return flat[:limit]


def extract_draft_clauses(key: str, text: str) -> list[dict]:
    snippet = first_sentences(text)
    head = text[:320]
    clauses: list[dict] = []
    cid = key.replace("_", "-").lower()

    # Pick whichever opening rule pattern appears EARLIEST in the passage (never let a late exception override the headline).
    candidates = []
    for kind, regex in (
        ("joint3", RE_JOINT_3),
        ("ordered", RE_ORDERED),
        ("ordered", RE_ORDERED_ALT),
        ("ordered", RE_ORDERED_FIRST),
        ("joint2", RE_JOINT),
        ("sole", RE_SOLE),
    ):
        m = regex.search(head)
        if m:
            candidates.append((m.start(), kind, m))
    candidates.sort(key=lambda x: (x[0], 0 if x[1] == "joint3" else 1))

    if candidates:
        _, kind, m = candidates[0]
        if kind == "joint3":
            stems = list(dict.fromkeys(m.groups()))
            clauses.append({
                "clause_id": f"{cid}-joint3",
                "kind": "joint",
                "operator": "AND",
                "stems": [{"stem": st, "role": "主", "priority": 1, "presence": "unspecified", "polarity": "required"} for st in stems],
                "condition_text": snippet,
                "fallback_clause_id": "",
                "consequence_text": f"Matched joint-3 pattern: {m.group(0)}",
            })
        elif kind == "ordered":
            a, b = m.groups()
            stems = [{"stem": a, "role": "主", "priority": 1, "presence": "unspecified", "polarity": "preferred"}]
            if b != a:
                stems.append({"stem": b, "role": "佐", "priority": 2, "presence": "unspecified", "polarity": "preferred"})
            clauses.append({
                "clause_id": f"{cid}-ord",
                "kind": "ordered",
                "operator": "SEQUENCE",
                "stems": stems,
                "condition_text": snippet,
                "fallback_clause_id": "",
                "consequence_text": f"Matched ordered pattern: {m.group(0)}",
            })
        elif kind == "joint2":
            a, b = m.groups()
            stems = list(dict.fromkeys((a, b)))
            clauses.append({
                "clause_id": f"{cid}-joint",
                "kind": "joint",
                "operator": "AND",
                "stems": [{"stem": st, "role": "主", "priority": 1, "presence": "unspecified", "polarity": "required"} for st in stems],
                "condition_text": snippet,
                "fallback_clause_id": "",
                "consequence_text": f"Matched joint pattern: {m.group(0)}",
            })
        else:
            a = m.group(1)
            clauses.append({
                "clause_id": f"{cid}-req",
                "kind": "required",
                "operator": "AND",
                "stems": [{"stem": a, "role": "主", "priority": 1, "presence": "unspecified", "polarity": "required"}],
                "condition_text": snippet,
                "fallback_clause_id": "",
                "consequence_text": f"Matched sole/primary pattern: {m.group(0)}",
            })
    else:
        clauses.append({
            "clause_id": f"{cid}-obs",
            "kind": "observation",
            "operator": "NOT_APPLICABLE",
            "stems": [],
            "condition_text": snippet,
            "fallback_clause_id": "",
            "consequence_text": "No simple opening regex matched; manual classical encoding owed.",
        })

    m_fb = RE_FALLBACK.search(head)
    if m_fb:
        missing, alt = m_fb.groups()
        clauses.append({
            "clause_id": f"{cid}-fb",
            "kind": "fallback",
            "operator": "OR",
            "stems": [{"stem": alt, "role": "fallback", "priority": 2, "presence": "unspecified", "polarity": "fallback"}],
            "condition_text": f"Fallback when {missing} is absent: {m_fb.group(0)}",
            "fallback_clause_id": "",
            "consequence_text": f"Matched fallback pattern: {m_fb.group(0)}",
        })

    seen_proh: set[str] = set()
    for m_p in RE_PROHIBIT.finditer(head):
        p_stem = m_p.group(1)
        if p_stem in seen_proh:
            continue
        seen_proh.add(p_stem)
        clauses.append({
            "clause_id": f"{cid}-proh-{p_stem}",
            "kind": "prohibited",
            "operator": "NOT_APPLICABLE",
            "stems": [{"stem": p_stem, "role": "忌", "priority": None, "presence": "unspecified", "polarity": "prohibited"}],
            "condition_text": f"Check full clause around: {m_p.group(0)}",
            "fallback_clause_id": "",
            "consequence_text": "Draft caution; verify whether conditional on pillar/branch context.",
        })

    return clauses


def main() -> None:
    data = json.loads(PASSAGES_JSON.read_text(encoding="utf-8"))
    passages = data.get("passages", {})
    out_clauses: dict[str, list[dict]] = {}
    stats = {"encoded_rule": 0, "observation_only": 0, "missing_passage": 0, "total_clauses": 0}

    for key, rec in passages.items():
        text = rec.get("diplomatic_text")
        if not text:
            stats["missing_passage"] += 1
            out_clauses[key] = []
            continue
        cs = extract_draft_clauses(key, text)
        out_clauses[key] = cs
        stats["total_clauses"] += len(cs)
        if cs[0]["kind"] == "observation":
            stats["observation_only"] += 1
        else:
            stats["encoded_rule"] += 1

    payload = {
        "source_revid": data.get("revid"),
        "source_sha256": data.get("witness_sha256"),
        "encoding_status": "draft",
        "stats": stats,
        "clauses": out_clauses,
    }
    OUT_JSON.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("Draft clause stats:", json.dumps(stats))
    for k in ("甲_酉", "甲_申", "甲_戌", "辛_午", "丁_子", "辛_寅", "己_午", "丙_卯"):
        print(f"  {k}: {[(c['kind'], [s['stem'] for s in c['stems']]) for c in out_clauses[k]]}")


if __name__ == "__main__":
    main()
