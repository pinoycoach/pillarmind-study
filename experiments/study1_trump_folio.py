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
    md = render_folio_markdown(folio)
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
        )
        print("Sealed folio:", json.dumps(seal_info, indent=2))


if __name__ == "__main__":
    main()
