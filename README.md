# PillarMind Private Study (Private Research Vault)

This repository is the **Da Vinci Private Study** room. A **private** GitHub backup remote is permitted only after privacy audit (`CHARTER_AND_STEWARDSHIP.md`); **no public repository** is permitted. Sealed folders (`studies/sealed/`) and offline private-people files (`private_people/`, `vault/`) always stay strictly local and offline.

## Two-Room Boundary

| Room | Path | Purpose |
|---|---|---|
| **Public (Autonomous)** | `<PILLARMIND_PUBLIC_REPO>` (`feat/energy-exchange`) | Live public Time & Season site, Railway API, guarded 1–6 Terrain Mirror. Strictly excludes medical/health, mortality, financial, legal, and predictive claims. |
| **Private Study (Human-in-the-Loop)** | `<PILLARMIND_STUDY_REPO>` (this folder) | Offline classical audits (Kimi 3.1 Pro), blind/sealed public-figure studies (never living private people in Git), and V9/V10 classical experiments. |

## One Math Core

Use `study_env.py` to import `resolver` directly from the public repo (read-only) so both rooms share a single deterministic calculation engine:

```python
import study_env
from resolver import resolve_chart
```

## Promote When Proven Rule

Improvements flow **one way only**:
1. Research, test, and verify here against classical Chinese sources (`子平真詮`, `窮通寶鑑`, `滴天髓闡微`, `神峰通考`, `三命通會`).
2. Promote to `pillarmind-kimi` (or `pillarmind-yinde`) **only** when a rule is:
   - source-verified,
   - deterministic and unit-tested, and
   - safe to run autonomously with zero human supervision.

## Layout
- `audits/` — Read-only Kimi 3.1 Pro audit scripts, reports, and `yinde_upstream_fixes.md`.
- `studies/` — Blind public-figure studies and explicit-consent Q&A notes.
- `experiments/` — Deeper classical BaZi experiments (120-row `窮通寶鑑` table, `順用/逆用/成敗救應`, V9/V10 structural-load research).
