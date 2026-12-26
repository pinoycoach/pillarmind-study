# PillarMind Private Study (Stealth — Local Only)

This repository is the **Da Vinci Private Study** room. It has **no public Git remote** and must never be pushed to a public repository.

## Two-Room Boundary

| Room | Path | Purpose |
|---|---|---|
| **Public (Autonomous)** | `c:\Users\PhiKi\Downloads\pillarmind-kimi` (`feat/energy-exchange`) | Live public Time & Season site, Railway API, guarded 1–6 Terrain Mirror. Strictly excludes medical/health, mortality, financial, legal, and predictive claims. |
| **Private Study (Human-in-the-Loop)** | `c:\Users\PhiKi\Downloads\pillarmind-study` (this folder) | Offline classical audits (Kimi 3.1 Pro), blind retrospective studies of public figures (never private people unless they explicitly ask), explicit-consent personal Q&A, and V9/V10 classical experiments. |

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
