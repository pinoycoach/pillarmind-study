"""Parse the frozen Chinese Wikisource 《穷通宝鉴》 into all 120 (day_stem, month_branch) passages."""
from __future__ import annotations

import hashlib
import json
import pathlib
import re

STUDY_ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC_DIR = STUDY_ROOT / "sources" / "qiongtong_baojian_wikisource"
WIKI_FILE = SRC_DIR / "穷通宝鉴.wiki.txt"
MANIFEST_FILE = SRC_DIR / "witness_manifest.json"
OUT_JSON = SRC_DIR / "qiongtong_120_passages.json"

STEMS = "甲乙丙丁戊己庚辛壬癸"
BRANCH_BY_MONTH = {
    1: "寅", 2: "卯", 3: "辰",
    4: "巳", 5: "午", 6: "未",
    7: "申", 8: "酉", 9: "戌",
    10: "亥", 11: "子", 12: "丑",
}
SEASON_FOR_BRANCH = {
    "寅": "三春", "卯": "三春", "辰": "三春",
    "巳": "三夏", "午": "三夏", "未": "三夏",
    "申": "三秋", "酉": "三秋", "戌": "三秋",
    "亥": "三冬", "子": "三冬", "丑": "三冬",
}

MONTH_TOKEN_MAP = {
    "正": [1], "一": [1],
    "二": [2], "三": [3], "四": [4], "五": [5], "六": [6],
    "七": [7], "八": [8], "九": [9], "十": [10],
    "冬": [11], "十一": [11],
    "腊": [12], "臘": [12], "十二": [12],
    "正二": [1, 2], "二三": [2, 3], "三四": [3, 4], "四五": [4, 5],
    "五六": [5, 6], "六七": [6, 7], "七八": [7, 8], "八九": [8, 9],
    "九十": [9, 10], "十十一": [10, 11], "冬腊": [11, 12], "十一十二": [11, 12], "十一二": [11, 12],
    "四五六": [4, 5, 6], "七八九": [7, 8, 9], "十冬腊": [10, 11, 12],
    "正二三": [1, 2, 3], "九十十一": [9, 10, 11], "十一十二正": [11, 12, 1],
}

MONTH_HEAD_RE = re.compile(
    r"^(?:''')?(?:<[^>]+>)*"
    r"(正二三|四五六|七八九|十冬腊|十一十二正|十一十二|十一二|正二|二三|三四|四五|五六|六七|七八|八九|九十|冬腊|十一|十二|[正一二三四五六七八九十冬腊臘])"
    r"月之?"
    r"([甲乙丙丁戊己庚辛壬癸][木火土金水]?)?"
)


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def split_stems_and_seasons(text: str) -> dict[tuple[str, str], str]:
    """Return {(stem, '三春'|'三夏'|'三秋'|'三冬'): section_text}."""
    stem_sections: dict[str, str] = {}
    matches = list(re.finditer(r"^==\s*论([甲乙丙丁戊己庚辛壬癸])[木火土金水]\s*==\s*$", text, re.M))
    for i, m in enumerate(matches):
        start = m.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        stem = m.group(1)
        body = text[start:end]
        # Cut off at next top-level heading `= ` or `== 论[木火土金水]` if present.
        nxt = re.search(r"^(=[^=]|==\s*论[木火土金水]\s*==)", body, re.M)
        if nxt:
            body = body[:nxt.start()]
        stem_sections[stem] = body

    out: dict[tuple[str, str], str] = {}
    for stem, body in stem_sections.items():
        s_matches = list(re.finditer(r"^===\s*(三[春夏秋冬])[甲乙丙丁戊己庚辛壬癸][木火土金水]\s*===\s*$", body, re.M))
        for i, sm in enumerate(s_matches):
            s_start = sm.end()
            s_end = s_matches[i + 1].start() if i + 1 < len(s_matches) else len(body)
            out[(stem, sm.group(1))] = body[s_start:s_end].strip()
    return out


def parse_season_paragraphs(stem: str, season: str, body: str) -> tuple[dict[int, dict], str]:
    """Split a season section line-by-line into month-keyed paragraph blocks."""
    # Strip wiki example chart tables `{| ... |}` so table cells never attach to headings.
    body_clean = re.sub(r"\{\|.*?\|\}", "", body, flags=re.S)
    # Normalize single-line month markers (`'''六月辛金'''`, `二月甲木，...`) into paragraphs.
    lines = [ln.strip() for ln in body_clean.splitlines() if ln.strip()]
    buckets: dict[int, list[str]] = {}
    combined_flags: dict[int, bool] = {}
    season_intro: list[str] = []
    current_months: list[int] | None = None
    allowed_months = [mo for mo in range(1, 13) if SEASON_FOR_BRANCH[BRANCH_BY_MONTH[mo]] == season]

    for ln in lines:
        clean = re.sub(r"'''", "", ln).strip()
        clean = re.sub(r"^<[^>]+>|<[^>]+>$", "", clean).strip()
        m = MONTH_HEAD_RE.match(clean)
        stem_ok = bool(m) and (not m.group(2) or m.group(2)[0] == stem)
        # Bare `十一二月` without stem name only fires on original bolded headings.
        if stem_ok and (m.group(2) or ln.startswith("'''")):
            tok = m.group(1)
            months = [mo for mo in MONTH_TOKEN_MAP.get(tok, []) if mo in allowed_months]
            if months:
                current_months = months
                is_combined = len(months) > 1
                for mo in months:
                    buckets.setdefault(mo, []).append(clean)
                    if mo not in combined_flags:
                        combined_flags[mo] = is_combined
                    elif not is_combined:
                        combined_flags[mo] = False
                continue
        if current_months is None:
            season_intro.append(clean)
        else:
            for mo in current_months:
                buckets[mo].append(clean)

    parsed: dict[int, dict] = {}
    intro_text = "\n\n".join(season_intro).strip()
    for mo in allowed_months:
        if mo in buckets:
            joined = "\n\n".join(buckets[mo]).strip()
            app = "seasonal_context_only" if combined_flags.get(mo) else "month_specific"
            parsed[mo] = {"text": joined, "applicability_status": app}
        elif intro_text:
            parsed[mo] = {"text": intro_text, "applicability_status": "seasonal_context_only"}
    return parsed, intro_text


def main() -> None:
    manifest = json.loads(MANIFEST_FILE.read_text(encoding="utf-8"))
    entry = manifest["entries"][0]
    raw_text = WIKI_FILE.read_text(encoding="utf-8")
    sections = split_stems_and_seasons(raw_text)
    print(f"Found {len(sections)} stem×season sections (expected 40)")

    passages: dict[str, dict] = {}
    counts = {"month_specific": 0, "seasonal_context_only": 0, "missing": 0}
    for stem in STEMS:
        for mo in range(1, 13):
            branch = BRANCH_BY_MONTH[mo]
            season = SEASON_FOR_BRANCH[branch]
            body = sections.get((stem, season), "")
            if not body:
                counts["missing"] += 1
                passages[f"{stem}_{branch}"] = {
                    "day_stem": stem,
                    "month_branch": branch,
                    "season": season,
                    "month_number": mo,
                    "applicability_status": "applicability_unresolved",
                    "diplomatic_text": None,
                    "passage_sha256": None,
                    "witness_id": f"zh-wikisource-rev-{entry['revid']}",
                    "oldid_url": entry["oldid_url"],
                    "witness_sha256": entry["sha256"],
                }
                continue
            parsed, _ = parse_season_paragraphs(stem, season, body)
            info = parsed.get(mo)
            if not info or not info["text"]:
                counts["missing"] += 1
                passages[f"{stem}_{branch}"] = {
                    "day_stem": stem,
                    "month_branch": branch,
                    "season": season,
                    "month_number": mo,
                    "applicability_status": "applicability_unresolved",
                    "diplomatic_text": None,
                    "passage_sha256": None,
                    "witness_id": f"zh-wikisource-rev-{entry['revid']}",
                    "oldid_url": entry["oldid_url"],
                    "witness_sha256": entry["sha256"],
                }
                continue
            counts[info["applicability_status"]] += 1
            passages[f"{stem}_{branch}"] = {
                "day_stem": stem,
                "month_branch": branch,
                "season": season,
                "month_number": mo,
                "applicability_status": info["applicability_status"],
                "diplomatic_text": info["text"],
                "passage_sha256": sha256_text(info["text"]),
                "witness_id": f"zh-wikisource-rev-{entry['revid']}",
                "oldid_url": entry["oldid_url"],
                "witness_sha256": entry["sha256"],
            }

    out = {
        "work": "穷通宝鉴 (Chinese Wikisource digital witness)",
        "revid": entry["revid"],
        "oldid_url": entry["oldid_url"],
        "witness_sha256": entry["sha256"],
        "counts": counts,
        "passages": passages,
    }
    OUT_JSON.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("Extraction counts:", json.dumps(counts))

    # Print key 8 seed rows for immediate inspection!
    print("\n=== KEY 8 SEED ROWS (FIRST 320 CHARS EACH) ===")
    for key in ("甲_酉", "甲_申", "甲_戌", "辛_午", "丁_子", "辛_寅", "己_午", "丙_卯"):
        rec = passages[key]
        txt = (rec["diplomatic_text"] or "").replace("\n", " / ")
        print(f"\n[{key}] status={rec['applicability_status']} len={len(txt)}")
        print(" ", txt[:320])


if __name__ == "__main__":
    main()
