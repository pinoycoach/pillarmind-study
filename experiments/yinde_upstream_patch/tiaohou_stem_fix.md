# Upstream Patch: Preserve Exact `F5-調候` Stem Priority in `pinoycoach/pillarmind-yinde`

## Problem
In `yinde/tables.py`, `TIAOHOU_MONTH[("甲", "酉")]` quotes:
> `八月甲木：木囚金旺。丁火為先，次用丙火，庚金再次。`

In `yinde/choose.py`, `choose()` converts `"丁火"` to `"fire"`, losing the exact stem `"丁"`.
Then `yinde/pipeline.py` calls `stems.yongshen_stem("fire", ...)`, which can pick an earlier visible `丙` over `丁` — contradicting `丁火為先，次用丙火`.

## Exact Diff to Apply in `pinoycoach/pillarmind-yinde`

### 1. `yinde/choose.py`
In `_result(...)`: keep optional `"preferred_stem": None`.
In the `F5-調候` branch:
```python
    if tiaohou is not None:
        preferred = tiaohou["pick"][0]
        element = STEM_ELEMENT[preferred]
        audit.append("F5: 調候 governs (the one case) — 用神 from the §6 "
                     "pick %s" % tiaohou["pick"])
        res = _result(element, "調候", "F5-調候", dict(CITATIONS["C4"]))
        res["preferred_stem"] = preferred
        return res
```

### 2. `yinde/pipeline.py`
When calling `stems.yongshen_stem(...)`:
```python
    if choice.get("preferred_stem"):
        yong_stem = choice["preferred_stem"]
        audit.append("F5-調候 exact stem preserved: %s" % yong_stem)
    else:
        yong_stem = stems.yongshen_stem(
            choice["element"], pillars, hidden_stems, audit, flags
        )
```

### 3. Regression Test to Add in `pillarmind-yinde`
- Build a balanced `甲` Day Master chart in `酉` month containing **both** `丙` (earlier pillar, e.g., Year or Month) and `丁` (later pillar, e.g., Hour).
- Assert `disp["yongshen"]["element"] == "fire"` AND `disp["yongshen"]["stem"] == "丁"` (never `"丙"`).

### 4. Re-Vendoring Into `pillarmind-kimi`
After merging and committing in `pinoycoach/pillarmind-yinde`:
1. Copy `yinde/*.py` whole into `pillarmind-kimi/yinde/`.
2. Recompute the SHA-256 hash and update `tests/test_service.py::test_the_yinde_copy_is_untouched`.
3. Run `pytest` across `pillarmind-kimi`.
