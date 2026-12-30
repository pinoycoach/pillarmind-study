# Upstream Design Contract: Dual-Slot `扶抑` + `調候` Output for `pillarmind-yinde`

Based on `audits/kimi_yinde_correspondence_review.md` and prototyped in `experiments/dual_slot_yinde.py`.

## Why
On extreme summer (`巳午未`) and winter (`亥子丑`) charts, `yinde` currently outputs a **single** collapsed `correspondences[0]` row from `扶抑` (e.g., `Earth / Center / yellow-ochre` on a synthetic summer `辛`-in-`午` chart), leaving `調候` (`Water / North / black-indigo-deep navy`) invisible whenever `yinde` is in `F1–F4` or `climate.py` returns `None`.

## Proposed v2 Schema Additions (Backward-Compatible)
Keep existing top-level fields intact during migration, and add:
- `fuyi_yongshen`: `{school, strength_heuristic, element, stem, path, rule, follower_check_fixed, review_flag, verification_status, caveats}`
- `tiaohou_yongshen`: `{school, day_stem, month_branch, season_kind, mandatory_climate_review, text_status, applicability_status, encoding_status, engine_eligible, clauses_diagnostic}`
- `schools_diverge`: `true | false | null` (`null` whenever `tiaohou_yongshen.engine_eligible` is `false`)
- `remedies`: list of school-labeled correspondence dicts:
  - Always includes `扶抑` when resolved and not an `open_tie`.
  - Includes `調候` **only** when `engine_eligible` is `true` (scan double-checked, month-specific, reviewed complete).
  - Never conflates traditional `五行取象 / 河圖` correspondences with efficacy or medical/financial promises.

## Safety Gate Before Public Promotion
Do **not** populate `yinde/climate.py` from `qiongtong_120_clauses_draft.json` until rows pass:
1. Printed-edition scan double-check (`text_status == "scan_double_checked"`).
2. Month-specific applicability (`applicability_status == "month_specific"`).
3. Manual clause review (`encoding_status == "reviewed_complete"`).
