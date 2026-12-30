"""Da Vinci Study #1 Runner — Donald Trump (Layers 7-10 Deterministic Folio).

Generates `studies/study1_trump_davinci_folio.md` with:
  - Layer 7: Separate secondary birth-time provenance (Astrotheme 10:54 EDT)
             vs. `tiaohou_table` witness provenance (`己/午`), plus `hour_known=true`
             vs. `hour_known=false` ablation.
  - Layer 8: Multi-school structural claim ledger keeping open escalations explicit.
  - Layer 9: Full 36 `節`-to-`節` atlas (`立春 2026` -> `立春 2029`), explicitly
             preserving quiet/null windows and window classifications.
  - Layer 10: Shuffled 6-chart matched `己`-in-`午` decoy cohort (1 target + 5 synthetic
              decoys), custodian key kept outside any masked analysis payload.

Sealing is opt-in via `--seal` so the steward can inspect the folio before freezing
an immutable SHA-256 package in `studies/sealed/` and `ledger/sealed_hashes.csv`.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import pathlib
import sys

STUDY_ROOT = pathlib.Path(__file__).resolve().parent.parent
if str(STUDY_ROOT) not in sys.path:
    sys.path.insert(0, str(STUDY_ROOT))

from davinci_folio import build_folio, render_folio_markdown, seal_folio  # noqa: E402

OUT_MD = STUDY_ROOT / "studies" / "study1_trump_davinci_folio.md"
SEALED_PARENT = STUDY_ROOT / "studies" / "sealed"
LEDGER_CSV = STUDY_ROOT / "ledger" / "sealed_hashes.csv"

OUTCOME_CUTOFF_UTC = "2026-12-30T00:00:00+00:00"
HONESTY_LABEL = "sealed_identity_known_mixed_prospective"

SUBJECT = {
    "label": "Study #1 — Donald Trump (Public-Figure Benchmark)",
    "birth_local": dt.datetime(1946, 6, 14, 10, 54),
    "tz": "America/New_York",
    "sex": "male",
    "hour_known": True,
    "source_class": "secondary_astrotheme",
    "source_note": (
        "1946-06-14 10:54 EDT (14:54 UTC; 09:54 local standard time after N70 DST removal) "
        "from Astrotheme secondary database — not a primary birth-certificate scan."
    ),
}

# Five synthetic matched `己` Day-Master x `午`-month decoys (non-famous dates).
DECOY_SPECS = [
    {"label": "synthetic_decoy_1942", "birth_local": dt.datetime(1942, 6, 15, 8, 15), "tz": "UTC", "sex": "male", "hour_known": True},
    {"label": "synthetic_decoy_1951", "birth_local": dt.datetime(1951, 6, 18, 14, 15), "tz": "UTC", "sex": "male", "hour_known": True},
    {"label": "synthetic_decoy_1956", "birth_local": dt.datetime(1956, 6, 11, 10, 15), "tz": "UTC", "sex": "male", "hour_known": True},
    {"label": "synthetic_decoy_1966", "birth_local": dt.datetime(1966, 6, 19, 16, 15), "tz": "UTC", "sex": "male", "hour_known": True},
    {"label": "synthetic_decoy_1976", "birth_local": dt.datetime(1976, 6, 16, 7, 15), "tz": "UTC", "sex": "male", "hour_known": True},
]

PROSPECTIVE_NOTE_MD = """## Retrospective Limit & Pre-Registered 2027–2028 Terrain Note

### Why Cuba / Why Now (December 28, 2026) — What This Chart Cannot Explain

- **Hard limit (stated plainly):** This chart **cannot explain why Cuba, why December 28, 2026, or the decision to strike**. Military actions are caused by human decisions, national-security strategy, intelligence assessments, alliances, and political pressure — never by a birth chart.
- **Engine record at `T10` (`大雪`, *Major Snow*, `庚子`, Yang Metal / Rat, `2026-12-07` → `2027-01-05`):** Even though Rat / Water (`子`) appears on the month pillar, both `沖 子午` (*Rat–Horse clash*) and `害 子未` (*Rat–Goat harm*) are **`ELIMINATED`** by 2026's two locked Fire frames (`三合 寅午戌`, *Tiger–Horse–Dog three-branch Fire combination*, and `三會 巳午未`, *Snake–Horse–Goat directional Fire meeting*).
- **No post-hoc rationalization:** Treating eliminated clash tokens as proof of calm — or inventing a retroactive story that "predicts" December 28 after seeing the headline — would be **post-hoc rationalization** (retrospective fitting). What 2026's terrain actually shows is **sustained, enclosed Fire–Earth concentration with zero natal Water across all 12 solar-node (`節`) intervals (`T00`–`T11`)**.

### Where the Terrain Moves in 2027 & 2028 — Pre-Registered Prospective Hypotheses

*Frozen before `立春` (*Start of Spring*) 2027 (`2027-02-04 01:46 UTC`). These are structural terrain windows to test openly — **not** predictions of wars, court rulings, elections, health, or market events.*

- **January 2027 transition (`T10` → `T11`, `小寒`, *Minor Cold*, `辛丑`, Yin Metal / Ox, `2027-01-05` → `2027-02-04`):** Final month of 2026's double Fire lock. Yin Metal (`辛`, the engine's `F4` discharge stem) surfaces openly (`丙辛`, Yang Fire–Yin Metal pairing `ESCALATED`, `gate=NOT_MET`) alongside `害 丑午` (*Ox–Horse harm*, `ESCALATED`).
- **2027 — `丁未` (Yin Fire / Goat, `T12`–`T23`, starting `2027-02-04 01:46 UTC`):**
  - `三合 寅午戌` (*Tiger–Horse–Dog Fire combination*) releases everywhere except `T16` (`芒種`, *Grain in Ear*, June `丙午` Yang Fire / Horse month), while `三會 巳午未` (*Snake–Horse–Goat Fire meeting*) stays `LOCKED_FULL` (hour-dependent).
  - **`丁壬合`** (*Yin Fire–Yang Water pairing*) ties/contests the decade's rare Yang Water (`壬` in `壬寅`, Yang Water / Tiger, 2024–2034) all year (`E-21`: never a certified Wood transformation).
  - Repeated Goat / dry Earth (`未`) favors hardening over easy compromise and reopens **`破 戌未`** (*Dog–Goat destruction*) as a non-firing scope escalation (`['as counted', 'NOT_FIRING']`) all year.
  - **Key 2027 structural windows to watch (not event forecasts):**
    - `T13` (`驚蟄`, *Awakening of Insects*, `癸卯`, Yin Water / Rabbit, Mar 5 – Apr 5): tested Water window; `六合 卯戌` (*Rabbit–Dog combination*) locks with unresolved transformation.
    - `T14` (`清明`, *Clear Brightness*, `甲辰`, Yang Wood / Dragon, Apr 5 – May 5): **`沖 辰戌`** (*Dragon–Dog clash*, `FULL_FORCE`) + `甲己` (*Yang Wood–Yin Earth pairing*) escalated.
    - `T17` (`小暑`, *Minor Heat*, `丁未`, Yin Fire / Goat, Jul 7 – Aug 7): **`歲月並臨`** (*year and month pillars coincide*) — peak repetition and binding on `丁壬`.
    - `T18` (`立秋`, *Beginning of Autumn*, `戊申`, Yang Earth / Monkey, Aug 7 – Sep 7): **`沖 寅申`** (*Tiger–Monkey clash*, `FULL_FORCE`) against decade Tiger (`寅`).
    - `T19` (`白露`, *White Dew*, `己酉`, Yin Earth / Rooster, Sep 7 – Oct 8): **`害 酉戌`** (*Rooster–Dog harm*, `FULL_FORCE`).
    - `T21` (`立冬`, *Beginning of Winter*, `辛亥`, Yin Metal / Pig, Nov 7 – Dec 7): densest escalation knot (9 unresolved rule/scope flags; Metal & Water appear under heavy binding).
    - `T23` (`小寒`, *Minor Cold*, `癸丑`, Yin Water / Ox, Jan 5 – Feb 4, 2028): Water alongside **`沖 丑未`** (*Ox–Goat clash*, `FULL_FORCE`); three-branch punishment `刑 丑戌未` (*Ox–Dog–Goat punishment*) remains `NOT_FIRING`.
- **2028 — `戊申` (Yang Earth / Monkey, `T24`–`T35`, starting `2028-02-04 07:31 UTC`):**
  - **Split year (cannot be averaged):** `沖 寅申` (*Tiger–Monkey clash* against decade Tiger `寅`) is **`FULL_FORCE`** in 6 months (`T25`, **`T26 清明 丙辰`** *Clear Brightness, Yang Fire / Dragon* double clash `沖 寅申` + `沖 辰戌`, `T29`, `T32`, `T34`, `T35`), **`ELIMINATED`** in 4 months (`T27` May, `T28` June — renewed double Fire lock, `T31` Sep, `T33` Nov), and **`ESCALATED`** in 2 bookend months (`T24` Feb, `T30` Aug).
- **Scoring discipline:** Score every interval — including quiet/null windows, misses, and non-events — only after each window closes, keeping documented historical/institutional context in a separate column from structural resonance.
"""


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--seal", action="store_true", help="Seal immutably into studies/sealed/ and append hash-only ledger row.")
    p.add_argument("--out", type=pathlib.Path, default=OUT_MD, help="Output Markdown folio path.")
    args = p.parse_args()

    folio = build_folio(
        SUBJECT,
        decoy_specs=DECOY_SPECS,
        start_year=2026,
        years=3,
        outcome_cutoff_utc=OUTCOME_CUTOFF_UTC,
        honesty_label=HONESTY_LABEL,
        seed=20261230,
    )
    md = render_folio_markdown(folio, notes_md=PROSPECTIVE_NOTE_MD)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(md, encoding="utf-8")

    atlas = folio["layer9_atlas_with_hour"]
    print(f"Wrote Da Vinci Folio -> {args.out}")
    print(f"  intervals={len(atlas)} ({atlas[0]['start_utc'][:10]} -> {atlas[-1]['end_utc'][:10]})")
    print(f"  quiet_windows={sum(1 for r in atlas if r['quiet_window'])}/{len(atlas)}")
    print(f"  decoy_batch={len(folio['layer10_decoy_batch'])} charts")

    if args.seal:
        seal_info = seal_folio(
            folio,
            SEALED_PARENT,
            LEDGER_CSV,
            preregistration={
                "study_name": "Study #1 — Donald Trump Da Vinci Folio (36-Jie Atlas)",
                "honesty_label": HONESTY_LABEL,
                "outcome_cutoff_utc": OUTCOME_CUTOFF_UTC,
                "birth_source_class": SUBJECT["source_class"],
                "years": [2026, 2027, 2028],
            },
            notes_md=PROSPECTIVE_NOTE_MD,
        )
        print("Sealed folio:", json.dumps(seal_info, indent=2))


if __name__ == "__main__":
    main()
