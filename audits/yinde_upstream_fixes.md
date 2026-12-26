# Upstream Fixes Owed to `pinoycoach/pillarmind-yinde`

Per `DECISIONS.md` N69 and `tests/test_service.py::test_the_yinde_copy_is_untouched`, the `yinde/` folder inside `pillarmind-kimi` (`feat/energy-exchange`) is a **pinned vendored copy** of `pinoycoach/pillarmind-yinde` at commit `d7fff7d` (SHA-256 `f92e11dfeae7eb7d36d4382c3f8eac293dc0c65756a8998cdb8c008a168d143f`).

It was intentionally **not** edited directly inside `pillarmind-kimi`. Apply these fixes in `pinoycoach/pillarmind-yinde`, re-vendor `yinde/` into `pillarmind-kimi`, and update the SHA-256 hash in `tests/test_service.py`.

---

## 1. `yinde/follower.py` — `HONGFAN_ORDER` Dominance Bug (`從格`)

**Problem:**
```python
dominant = [e for e in HONGFAN_ORDER
            if is_load(dm_element, e) and tally[e] >= 3]
if not dominant:
    return None
return dominant[0]  # 洪範 order if more than one qualifies
```
- If two load elements have `tally >= 3`, `dominant[0]` picks by `HONGFAN_ORDER` rather than the highest count (so a 3-character Water load can beat a 4-character Fire load).
- Ties between equal-count load elements should stay **open (`None`)**, not be broken arbitrarily by element order.

**Fix:**
```python
dominant = [e for e in HONGFAN_ORDER
            if is_load(dm_element, e) and tally[e] >= 3]
if not dominant:
    return None
max_count = max(tally[e] for e in dominant)
top = [e for e in dominant if tally[e] == max_count]
if len(top) != 1:
    return None  # tied dominance: leave open rather than guess
return top[0]
```

**Deeper classical follow-up (from Kimi 3.1 Pro Audit 2):**
- `tally[e] >= 3` alone does not verify `月令`, `透干`, or `成勢` for `從格`, nor does it distinguish `從財` / `從殺` / `從兒` / `從勢` or check `化格` / `專旺格`. Keep `C8` marked `CLAIM TO VERIFY` until sourced rules are implemented.

---

## 2. `yinde/climate.py`, `yinde/choose.py`, `yinde/stems.py`, `yinde/pipeline.py` — `F5-調候` Exact Stem Preservation

**Problem:**
In `TIAOHOU_MONTH[("甲", "酉")]`, the classical 《窮通寶鑑》 quote is:
> 「八月甲木：木囚金旺。丁火為先，次用丙火，庚金再次。」

`choose.py` converts `tiaohou["pick"]` (`"丁火"`) to generic `"fire"`, and `stems.yongshen_stem()` then picks the earliest visible/vault `"fire"` stem — so if `丙` appears in an earlier pillar than `丁`, `丙` overrides `丁`, contradicting 「丁火為先，次用丙火」.

**Fix:**
- Preserve `tiaohou["pick"][0]` (e.g., `"丁"`) in `choice` for `rule == "F5-調候"`.
- In `pipeline.py`, when `choice["rule"] == "F5-調候"` and `tiaohou` names an exact stem, use that exact stem for `yongshen["stem"]` (or pass `preferred_stem` into `stems.yongshen_stem()`), and add a regression test with a `甲` Day Master in `酉` month having both `丙` (earlier pillar) and `丁` (later pillar) verifying `yongshen["stem"] == "丁"`.

---

## 3. Additional Upstream Audit Items (Lower Immediate Risk / Experimental Labeling)

From `kimi_audit_2_pr_code_vs_classics.md`:
- `yinde/strength.py`: `score_chart()` ignores hidden load while rewarding hidden support (`+0.5`, capped at `+1.0`); capped cells do not display a cap-adjustment line so cell sums can differ from `score`.
- `yinde/choose.py`: `F2` can emit `食傷` on a weak Day Master despite `C2` warning; `F4`'s `output → wealth → authority` priority and `F5-fallback`'s least-nonzero-element rule lack classical citations (`神峰通考` `病藥` is not yet implemented).
- `yinde/stems.py`: `KIND_PRIORITY` ranks hidden vault stems above visible `透干`; `instances_of(..., exclude_day_master=False)` can select the Day Master itself as its own `用神` instance; `xiangshen()` maps `扶抑` helper elements to `相神` and cites `C11` (which defines `格局相神`, not `扶抑` helpers).
- `yinde/climate.py`: Currently only 2 of the 120 Day-Stem × Month 《窮通寶鑑》 entries are populated (both `甲`).
