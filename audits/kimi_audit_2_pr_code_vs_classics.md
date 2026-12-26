<!-- KIMI READ-ONLY AUDIT | model: kimi-k3.1-pro | finish_reason: stop | prompt_tokens: 65743 | completion_tokens: 37541 | total_tokens: 103284 -->

# Read-only audit result

**Scope:** static inspection of the supplied `origin/feat/energy-exchange` files and the resolver diff toward `escalation-index-registration-2026-12-08`. No files were changed and no live requests were made. `yinde/emit.py`, `resolver/projection.py`, `chart_card.py`, tests, and the front end were not supplied, so their behavior cannot be certified here.

## Executive verdict

The four-stage architecture is real, but the guide currently overstates both its **classical validity** and its **safety guarantees**:

- The code is highly deterministic, but **deterministic does not mean classical**. Several public tags are numerical or lexical house heuristics with no demonstrated basis in 《子平真詮》, 《窮通寶鑑》, 《滴天髓》, or 《神峰通考》.
- Stage 3 is well constrained structurally: Haiku drafts sections 1–5, the sixth section is a fixed closing seal, and raw birth date/city/sex/calendar year are not put into the model brief.
- Stage 4 is **not a zero-tolerance guarantee**. The Python exclusions have substantial gaps, and the actual primary checker can be Jev at **0.70**, not the guide’s uniform `P(true) >= 0.85`.
- `origin/feat/energy-exchange` is missing the important **N66 escalation-index registration fix**. This can hide E-38/E-23-scope open questions from `terrain.py`.
- The unmerged diff is **not safe to apply wholesale**: it mixes the N66 fix with older clock/DST, CLI, and sex-requirement code that would regress the public branch.
- `yinde` contains some sound elementary tables and appropriately flagged uncertainties, but its strength score, 從格 gate, F2–F5 selection, vault priority, and 相神 construction do not justify a “locked” classical remedy.

My release recommendation is: **do not describe the current output as 100% guide-compliant or classically verified until the Critical/High items below are addressed.**

---

# 1. Architecture reality check: guide versus code

## Stage 1 — `resolver/`: mostly present, but “exact” needs qualification

The guide correctly says that the resolver, not an LLM, derives:

- 四柱 through `resolver/derive.py`;
- 藏干 through `_hidden()` and `LunarUtil.ZHI_HIDE_GAN`;
- 日柱旬空亡 through `_void()`, including an explicit ten-pillar 旬 enumeration;
- 大運 through `_decade_at()`;
- 流年 and other requested layers through `derive()`;
- 合、會、沖、刑、害、破 through `resolver/resolve.py`.

Important qualifications:

1. **The resolver is deliberately not always exact or settled.** It has hard stops, candidate worlds, `ESCALATED`, `UNDETERMINED`, and uncertified formation proposals. That is good scholarly design, but the guide should say “deterministic with explicit unresolved cases,” not imply every chart receives one verified map.
2. `resolve()` also attaches `formation` and palace material. Thus “zero interpretation happens here” is slightly too strong, although `derive_formation()` carefully calls its output a proposal and never operator-certifies it.
3. Some classical interaction coverage is intentionally incomplete:
   - Two legs of 寅巳申 or 丑戌未 are placed in `omissions`, not treated as active 刑.
   - 空亡 is explicitly “note only; void branches participate at full weight,” which is a house ruling, not a universally shared classical treatment.
   - 三合/三會 carry a frame element without `TRANSFORMED`; that is U6’s declared rule, not a consensus statement covering every school.

## Stage 2 — five tags exist, but they are not equally “locked”

| Guide tag | Actual implementation | Audit |
|---|---|---|
| Climate 調候 | `terrain._climate_tag()` independently counts visible Water/Fire stems and selected branches | **Not `yinde.climate` and not a classical 調候 lookup.** It is an undocumented temperature/dampness heuristic. |
| Architecture 格局 | `terrain._architecture_tag()` reads `resolver/formation.py`, then calls `_month_tensioned()` | Matches the broad description, but **`Intact` is not classical 成格**, and the unresolved special-formation gate is ignored. |
| Capacity 扶抑 | `terrain._capacity_tag()` maps the `yinde` score verdict | Mechanically aligned with `yinde`, but inherits the non-classical strength formula. |
| Balance element | `terrain._balance_info()` reads `correspondences[0]` | There is a narrow alignment guarantee: `service.chart()` also uses `correspondences[0]` for `remedy`, so both consumers use the same row. This does **not** establish that the element is classically correct. |
| Active-year terrain | `terrain._season_tag()` examines selected transit clashes, punishments, and formed branch combinations | A house weather heuristic. It is not derived from 喜忌, 用神, or a classical good/bad valuation of 合沖. |

Additional divergences:

- The guide calls the balance element `通關 / 調候`, but the actual `yinde` path can be `化`, `制`, `扶`, `抑`, `從`, `調候`, `通關`, or `F5-fallback`. The public label therefore conceals the school and selection path.
- On an unknown-hour chart, climate is still calculated from three pillars even though the missing hour can change its counts and its result.
- If mirror generation is unavailable, `compose_mirror()` returns `None` before exposing the brief. Consequently, **the fallback response does not contain the five Stage 2 tags at all**; `tags` are returned only with a successful mirror.
- If transit resolution fails, `service.chart()` silently sets `transit_map = None`, after which `_season_tag()` returns **“Consolidation & Rest.”** An unavailable calculation is thereby converted into a substantive terrain verdict.

## Stage 3 — substantially matches the guide

`terrain.draft_mirror()` does what the guide broadly claims:

- It sends an identity-reduced JSON brief rather than raw birth data.
- It requests exactly the five section keys.
- It does not ask Haiku to calculate pillars or choose a remedy.
- `mirror["closing"] = CLOSING_SEAL` supplies section 6 deterministically, and the wording matches the guide.
- `hour_known`, open tags, `has_transformation`, and `escalations_open` are included in the brief.

The brief is **identifier-minimized**, but “strictly identity-blind” should not be confused with anonymity. A complete four-pillar combination can substantially narrow a birth date within a 60-year cycle, and the hour pillar narrows the birth time. No direct name, date, city, sex, or calendar year is sent, which is the defensible claim.

## Stage 4 — real, but materially weaker than documented

Positive fail-safe behavior:

- Missing API keys produce `mirror: null`.
- Missing checker answers score as zero.
- Verification failure produces one retry, time permitting.
- Most request/JSON/API errors fall back without sending mirror prose.

Material differences:

1. **Jev can be the only effective gate.** With `JEV_API_KEY` set, it is tried first; if it answers, Gemini is not also consulted. `JEV_THRESHOLD = 0.7`, contrary to the guide’s universal 0.85 statement.
2. `_questions_for()` drops `respects_open_items` when nothing is open, so the gate does not always ask eight questions.
3. The Python checker does not verify most tag fidelity. It checks section presence, selected regexes, some transformation wording, and Chinese pillar pairs. Tag fidelity is largely delegated to the probabilistic model checker.
4. The claim of “calibrated `P(true)`” cannot be established from these files; the code merely interprets `answers[qid]["noul"]` as a float.
5. `build_terrain_brief()` runs outside `compose_mirror()`’s per-attempt `try`. Its docstring promise that “anything at all goes wrong” returns `None` is therefore not strictly true.
6. `service.py`’s module docstring still says the service “calls nothing: no outbound network, no language model.” That is now false when `include_mirror=True`.

---

# 2. `yinde/` classical logic audit

## 2.1 Sound foundations worth retaining

Several elementary components are correct or appropriately cautious:

- `tally.visible_tally()` counts the eight visible characters by 正五行 and excludes 納音 and hidden stems. That is a legitimate **tally**, provided it is not treated as strength.
- `tables.ten_god()` correctly derives the broad classes 比劫、印、食傷、財、官殺 from generation/control relations.
- `MAIN_QI` is the standard 本氣 table.
- The 河圖 number pairings and usual color/direction correspondences are recognizable traditional correspondences.
- `guard.validate_pillars()` correctly rejects stem/branch polarity mismatches.
- C8 and C10 are explicitly unverified and set review flags.
- C9 is correctly described as 徐樂吾’s 扶抑 tradition, **not** silently attributed to 沈孝瞻.
- Unknown 調候 pairs return `None` rather than inventing a book quotation.

Those good epistemic markers are weakened when downstream public tags treat the resulting disposition as locked.

## 2.2 `strength.py`: this is not classical 得令、得地、得勢

`score_chart()` implements exactly:

- Month branch 本氣: support `+2`, load `−2`.
- Year/day/hour branch 本氣: support `+1`, load `−1`.
- Each non-Day-Master visible stem: support `+1`, load `−1`.
- Hidden support beyond 本氣: `+0.5` each, capped at `+1.0` for the whole chart.
- `score >= 1`: strong; `score <= -1`: weak; otherwise balanced.
- `needs_review()` when `−2 < score < +2`.

No supplied classical citation establishes these weights, the global cap, or the thresholds. More importantly, the formula has structural distortions:

1. **Hidden load is ignored while hidden support is rewarded.** This is asymmetric and biases the score upward.
2. All non-month roots are flattened. 本氣 roots, 中氣/餘氣 roots, 祿旺, 墓庫, and the Day branch’s particular rooting are not distinguished in a classical manner.
3. Visible stems receive identical weight whether rooted, rootless, combined away, or supported by the month.
4. 三合、三會、六合、沖刑 and resolved transformations never affect the score.
5. Month 本氣 is not, by itself, a complete 得令 analysis; 月令藏干、透出、人元司令 and the whole configuration are absent.

《滴天髓·體用》 says 「道有體用，不可以一端論也，要在扶之抑之得其宜」. That supports context-sensitive 扶抑, not this numerical rubric. The score may remain as an explicitly named **experimental heuristic**, but should not be presented as a locked classical verdict.

There is also a trace defect: when hidden support exceeds the cap, `step_c.cells` still contains every `+0.5` cell. Summing the displayed cells therefore does not necessarily reproduce `score`; a cap-adjustment cell or applied/raw marker is needed.

## 2.3 `climate.py`: only two narrow 甲 wood rows exist

The table contains:

- `(甲, 酉)` → 丁火;
- seasonal 甲 in 申、酉、戌 → 丁火.

Every other pair returns unverified. That is a very small specimen table, not a general 調候 implementation.

Further, `choose()` lets 調候 govern only in the balanced/F5 case. Strong and weak charts can have a live book row recorded but not used. That is a house priority rule, not something established by the quoted 《窮通寶鑑》 passages.

Most importantly, the quoted text is stem-specific:

> 「八月甲木：木囚金旺。丁火為先，次用丙火，庚金再次。」

But `choose()` reduces the pick to `STEM_ELEMENT["丁"] == "fire"`, and `stems.yongshen_stem()` subsequently selects any available Fire stem. If 丙 appears in an earlier pillar than 丁, ordinary visible-stem priority can select **丙 before 丁**, contradicting 「丁火為先，次用丙火」. The exact stem and its stated priority must survive the pipeline.

## 2.4 `follower.py`: the 從格 gate is both under-evidenced and capable of choosing the wrong “dominant” element

The gate requires:

- weak verdict;
- no support among non-Day-Master visible stems;
- no support in any branch 本氣;
- no support in any hidden stem;
- one load element with visible tally at least 3.

The zero-support requirement is conservatively strict, but the positive evidence for 從格 is insufficient:

- no requirement that the dominant force be 月令, 透干, or otherwise 成勢;
- no separation of 從財、從殺、從兒、從勢;
- no 真從/假從 analysis;
- no treatment of 化格 or 專旺格;
- three visible characters out of eight can qualify even where several different loads compete.

There is a concrete selection bug as well:

```python
dominant = [e for e in HONGFAN_ORDER
            if is_load(dm_element, e) and tally[e] >= 3]
return dominant[0]
```

This returns 洪範 order, **not the element with the greatest tally**. If two load elements qualify, a three-character element can be selected ahead of a four-character element merely because it occurs earlier in `HONGFAN_ORDER`. A tie should remain open, not be settled by an arbitrary element order.

The resolver’s own `SPECIAL_GATE` says absence of 化格/從格/專旺格 cannot be confirmed. `yinde` does not close that gap, and `terrain.py` does not honor it.

## 2.5 `choose.py`: rule-by-rule findings

| Rule | Audit |
|---|---|
| **F1** | The C2 quotation 「煞重身輕，用食則身不能當，不若轉而就印」 supports considering 印 in a 煞重身輕 case. It does not prove that `authority tally >= 2` is equivalent to 煞重, nor that any hidden 印 anywhere is sufficient for 殺印相生. F1 also applies to 正官 although the citation is 論偏官. |
| **F2** | Weak + authority ≥2 + no 印 selects 食傷 output to 制官殺. Without further support analysis, this can 泄 an already weak Day Master—the precise concern in C2. The code admits there is no citation but still emits an element. This should remain open or require human review, not become a remedy. |
| **F3** | Weak without dominant authority chooses 印 if present anywhere, otherwise 比劫. That is a plausible broad 扶抑 heuristic, but 印 versus 比劫 depends on whether the load is 財、官殺、食傷, whether 印 is rooted or broken, and whether 比劫 creates another problem. No citation supports this reduced decision tree. |
| **F4** | Strong chooses output, then Wealth, then authority, based on presence anywhere. C9’s 「日元強者抑之，日元弱者扶之」 does not establish this priority or hidden-presence rule. For a strong chart outside the review margin, this can be emitted with `review_flag=False`, despite the unsupported sequence. |
| **F5-調候** | Limited to the small 甲 table and loses the exact 丁/丙 priority as described above. |
| **F5-通關** | The generation formula itself is correct: if A 克 B, `GENERATES[A]` can mediate A→mediator→B, e.g. 金克木取水. But two load tallies ≥2 do not prove two entrenched opposing forces or that the mediator is rooted and usable. C10 is unverified. |
| **F5-fallback** | Selecting the least-represented **nonzero** visible element has no demonstrated classical basis. It is neither 調候 nor established 通關, and it is not a 神峰通考 病藥 procedure. |

There is **no actual 病藥 implementation**: no identification of the chart’s 病, no demonstration that a chosen 藥 removes it, and no 《神峰通考》 rule in the selection pipeline. F5-fallback in particular should not be described as 病藥.

`_pattern_strict()` also has a naming inconsistency: it can return `官印相生`, while `PATTERN_GENERIC_F1` remains `殺印相生`. And a 殺印/官印 name can be assigned without requiring a visible, effective 印.

## 2.6 `stems.py`: vault priority and 相神 are problematic

### 用神 instance selection

`KIND_PRIORITY` makes `vault_hidden` outrank a visible stem. A hidden stem in 辰、戌、丑、未 can therefore beat a visible 透干 stem. That reverses the usual practical importance of 透干 versus a hidden 庫藏 instance, and no classical citation establishes the rule. The code calls SP-3 provisional, which is appropriate, but:

- review is flagged only when the selected **stem character** changes;
- if vault priority changes the pillar or instance but selects the same character, the change is invisible;
- 庫/墓 status is not simply an automatic priority label independent of strength.

When 比劫 is the chosen element, `instances_of(..., exclude_day_master=False)` can select the Day Master’s own stem as 用神. The Day Master is the 體 being assessed; returning its own stem as the 用神 instance avoids the otherwise appropriate “element absent” condition.

### 相神

`xiangenshen()` treats 相神 largely as a helper element for 扶抑:

- 印 as 用神 → 比劫 as 相神;
- 比劫 as 用神 → 印;
- F4 → the element generating the 用神.

That is not what C11 establishes. 《子平真詮·論相神緊要》 says:

> 「凡全局之格，賴此一字而成者，均謂之相也。」

This is a 格局-completion concept, not a generic second remedy element. The current mapping can even recommend an element that `unfavorable_elements()` names unfavorable—for example, a strong chart can receive more support through its 相神 while support is listed as unnecessary.

The audit line “C11 verified” is appended whenever `xs is not None`, but C11 verifies the quotation, **not this mapping**.

## 2.7 Correspondence remedies

The colors, directions, and 河圖 numbers are defensible as traditional **correspondence symbolism**. The supplied corpus expressly distinguishes that from personalized modern “lucky color/number” prescriptions.

Accordingly, `service.py`’s public field name `remedy` overstates what has been demonstrated. A safer public description is “symbolic element correspondence, experimental and without claimed efficacy,” especially when the element came from F2, F4, follower, or F5-fallback.

---

# 3. `resolver/` audit

## 3.1 Interaction tables: mostly accurate, with declared scope limits

The following are standard:

- 六沖, 六合, 三合, 三會;
- 六害 and 六破;
- 五合 and their usual target elements;
- 辰午酉亥自刑;
- 子卯刑 and the two three-branch 刑 sets;
- Day-pillar 旬空 enumeration;
- 五虎遁/五鼠遁 consistency checks.

The conservative world/escalation machinery is a substantial strength. In particular:

- same-layer U8 capture disputes are not silently resolved;
- natal 二不沖一 and transit scope are distinguished;
- a Day Master’s own 五合 is not casually transformed without 化格;
- transformation gates and blockers are recorded;
- the 戊癸 primary-month emendation is labeled rather than hidden in code.

Caveats:

1. `_combination_with_month()` in `formation.py` checks only whether the three branch characters are present. It does not check whether the resolver actually formed that combination, so it can over-escalate; conversely, it does not cover every 六合/月令變化 case.
2. Two-branch portions of 寅巳申 and 丑戌未 are only omissions. Since `reading.compose()` does not expose `omissions`, a public reader can receive no indication of that scope limit.
3. 三合 “half-frame” reporting accepts any two distinct legs, including pairs without the cardinal branch. That should be described as a loose repo tendency note, not a uniform classical 半合 rule.
4. `STEM_GATE_KNOWN["戊癸"]` uses the labeled emendation 寅午戌 for the transmitted 丙午戌. Where that emendation permits a transformation, `reading.py` does not surface the textual caution. For public fidelity, it should be an explicit house ruling or open candidate.
5. Pillar-wide stem blockers inspect all supplied surface stems, including transit stems. 三命通會’s 「柱有某字」 normally requires an explicit natal-versus-歲運 interpretation; the current cross-layer application is not separately escalated.

## 3.2 `formation.py`: a careful proposal engine, not 格局成敗

Good features:

- 本氣透出, then one visible 中氣/餘氣;
- 子午卯酉 fixed handling, including the declared 午=丁 rule;
- 透出 excludes the Day Master and transit stems;
- unknown-hour enumeration uses the correct 五鼠遁 formula;
- 雜氣, multiple secondary stems, no visible stem, 建祿/月劫 all escalate rather than inventing an answer.

But the output is only a Month Command proposal. It does not implement:

- 順用/逆用;
- 相神成格;
- 格局成敗及救應;
- confirmed absence of 化格、從格、專旺格.

《子平真詮·論用神》 makes 格局 more than “Month Command Ten God plus no clash”:

> 「財官印食，此用神之善而順用之者也；殺傷劫刃，用神之不善而逆用之者也。」

Therefore `terrain._architecture_tag()`’s `Intact` is not justified. `_month_tensioned()` merely looks for `FULL_FORCE` 沖、害、刑 touching `natal.month`; it even omits 破. “No selected full-force interaction touching the month” is not “格局 intact.”

## 3.3 N66: the important missing fix

On the public branch, these non-forking escalations are converted directly with `.to_json()`:

- `_against_locks()` — E-38;
- `_scope_escalation()` — E-23-scope;
- `_pair_pool()` — transit E-23-scope;
- `_punishments()` — duplicate-leg 三刑 E-23-scope.

Because they do not pass through `World.pick()`, they are not entered in `world.seen`. Consequently, they can be absent from:

```python
resolve()["escalations"]
```

The interaction record itself may still contain an `ESCALATED` outcome, but `terrain._has_open_escalations()` relies principally on `field_map["escalations"]`. It can therefore set `escalations_open=False`, failing to trigger the guide’s required open/contested-detail disclosure.

The unmerged branch’s change to pass those escalations through `world.pick(...)` is the correct minimal repair:

- it registers the escalation through `World.seen`;
- `forks=False` still prevents candidate-world creation;
- it does not otherwise alter the resolution result.

Tests should assert both:

1. the relevant `escalations` key exists for E-38 and every E-23-scope variant; and
2. `build_terrain_brief()["escalations_open"]` becomes true.

### Do not merge the whole displayed diff

The same diff also contains unrelated older behavior that would regress `origin/feat/energy-exchange`:

- removal of `_check_clock()`, `_saving()`, and the pinned tzdata rule-text work;
- reversion of N70 local-standard-time handling;
- making `sex` mandatory again;
- removal of several input-error and output-error handlers in `__main__.py`;
- CLI defaults that can request transit layers without `as_of`;
- reversion of the 虛歲/start-age correction.

**Cherry-pick only the N66 `resolve.py` registration changes and their tests.** The added `stem_element()` and `pair_key()` helpers are not needed to effect that repair.

---

# 4. `reading.py` and `terrain.py` fidelity

## 4.1 `reading.py`: generally careful, with minor source-collation issues

Strengths:

- The Ten Gods polarity definitions in `TEN_GODS` are correct.
- The reading does not calculate strength, prescribe decisions, or invent additional interactions.
- Escalated candidates and open explanations are retained through `_settled()`.
- The Day Master combining caution is preserved.
- `LIMITS` clearly rejects prediction, advice, and element-count-as-strength.
- Unknown birth hour is stated plainly.
- The verses are identified as 《滴天髓》天干 text with the project’s own translation, rather than being confused with 任鐵樵 commentary. That agrees with the corpus’s requirement to separate textual layers.

Items to verify before calling the text source-faithful:

1. The commonly transmitted verse is often printed **「庚金帶煞，剛健為最」**, while the code has 「剛強為最」.
2. The commonly transmitted 壬 verse is often **「壬水通河，能泄金氣」**, while the code has 「壬水汪洋，能洩金氣」.

These may be witness variants, but the pinned Wikisource `oldid` and a scan must decide. If they are variants, label the witness; if the pinned page prints the common wording, correct the transcription. The corpus specifically warns against treating an online transcription as a fully collated edition.

The interaction “geometry” descriptions are useful modern explanations, not classical definitions. In particular, 六合 as branches that “mirror each other across the ring” should remain explicitly expository rather than being cited as a classical rule.

## 4.2 `terrain.py`: concrete guardrail gaps

`check_facts()` does not enforce the guide’s zero-tolerance language. For example, the current regexes can allow:

- `you should change careers` — prescriptive, but not one of the enumerated `you should ...` verbs;
- `you will be promoted` — a specific prediction not covered by `prediction_fatalism`;
- `insomnia` or `headache` — physical symptoms absent from the medical pattern;
- `debt` or `financial advice` — not reliably covered by the financial pattern;
- an explicit raw strength score — prohibited by the prompt but not checked by Python.

Other fidelity gaps:

- There is no deterministic requirement that an unknown-hour draft **explicitly state** that hour-dependent matters remain open. Avoiding a settled verdict is not the same as making the required disclosure.
- There is no deterministic check that an `escalations_open` disclosure actually appears.
- If `has_transformation` is true anywhere in either map, **any** “transforms into” wording is allowed; it is not checked against the actual pair or target element.
- `becomes Fire` or `changes into Metal` is not covered by `_TRANSFORMATION_CLAIM`.
- Pillar hallucination checking recognizes only contiguous Chinese stem-branch pairs, not English renderings or incorrect Day Master element statements.
- Haiku values are coerced with `str(...)`; nested JSON values can become nonempty string representations instead of being rejected as schema violations.
- The required 2–4 sentences per section are not checked.
- `_balance_info()` returns `Open (Birth Hour Unknown)` when correspondence rows are missing even if `hour_known=True`; that is the wrong reason and should be `Open (Unsettled)` or an error.

The model gate is useful additional screening, but it cannot turn these omissions into a deterministic 100% guarantee.

---

# 5. Prioritized findings

| Severity | File / function | Finding and classical basis | Recommended fix |
|---|---|---|---|
| **Critical** | `terrain.py`: `_FORBIDDEN_PATTERNS`, `check_facts()`, `check_with_gemini_decision()` | Stage 4 does not enforce the guide’s zero-tolerance exclusions; Jev can pass at 0.70 rather than 0.85. Several predictions, commands, symptoms, and open-item omissions have concrete bypasses. | Expand deterministic negative and positive checks, validate exact JSON string schema, require explicit open-hour/escalation statements, red-team every exclusion, and make guide/threshold/checker behavior identical. Stop claiming 100% exclusion based on the current gate. |
| **High** | `resolver/resolve.py`: `_against_locks()`, `_scope_escalation()`, `_pair_pool()`, `_punishments()` | Missing N66 registration hides E-38/E-23-scope from the escalation index and potentially from the mirror’s open-item disclosure. | Cherry-pick the `world.pick()` registration changes only; add escalation-index and `escalations_open` regression tests. |
| **High** | `terrain.py`: `_climate_tag()` | Arbitrary visible-character counts are called 調候. 《窮通寶鑑》 instead selects specific stems by Day Stem and month. The missing hour can also alter the result. | Replace with a cited Day-Stem/month implementation or return `Open (Unverified)`. Do not present this heuristic as classical 調候; make it hour-open where the hour can change it. |
| **High** | `resolver/formation.py`: `SPECIAL_GATE`; `terrain.py`: `_architecture_tag()`, `_has_open_escalations()` | Every chart carries an unconfirmed special-formation gate, yet architecture can be labeled settled and `Intact`. This also permits 專旺/從/化 charts to receive an inappropriate ordinary 扶抑 remedy. | Until absence can be established, mark architecture open and expose the special-formation caveat. Rename `Intact` to the exact mechanical finding or implement cited 格局成敗 logic. |
| **High** | `terrain.py`: `_season_tag()`; `service.py`: `chart()` | Transit failure becomes “Consolidation & Rest.” Formed 合 automatically means low friction and selected 沖/刑 automatically means high friction, without 喜忌 or 用神 analysis. 《子平真詮》’s 刑沖會合解法 does not support such universal valuations. | Return `Open/Unavailable` on resolution failure. Describe interactions mechanically, or calculate weather only with a cited, reviewed喜忌 layer. |
| **High** | `yinde/strength.py`: `score_chart()`, `verdict_for()` | Numeric 扶抑 weights and thresholds have no cited classical basis; hidden load is ignored, roots and combinations are flattened, and the formula is not a complete 得令得地得勢 procedure. | Label it experimental and always review, or rebuild with traceable root/month/strength evidence and interaction handling. Reconcile capped cells with the displayed score. |
| **High** | `yinde/follower.py`: `follower_gate()` | Three visible load characters can establish 從格 without 月令/成勢 analysis; 洪範 order can select a less numerous element over a more numerous one. 化格 and 專旺 are absent. | Select by actual dominance only as one evidentiary input, leave ties open, require positive 從勢 evidence, and do not emit an automated 從格 remedy while C8 remains unverified. |
| **High** | `yinde/choose.py`: F2, F3, F4 | F2 can prescribe 食傷 to a weak chart despite C2’s warning; F4’s output→Wealth→authority priority is not entailed by C9. F4 can appear without a first-pass flag. | Keep unsupported cases open. Require separate citations and conditions for 印、比劫、食傷、財、官殺 selection, including rooting and obstruction. |
| **High** | `yinde/choose.py`: F5-fallback and F5-通關 | Least-nonzero-element selection is not classical 病藥 or 扶抑. 通關’s generation formula is sound, but its firing conditions do not establish a usable mediator. No 《神峰通考》病藥 procedure exists. | Remove the fallback as a settled remedy. Implement an explicit 病/藥 assessment or label the result experimental; require mediator presence, strength, and freedom from obstruction. |
| **High** | `yinde/climate.py`, `choose.py`, `stems.py`: F5-調候 / `yongshen_stem()` | Reducing 丁火 to Fire can select 丙 before 丁, contrary to 「丁火為先，次用丙火」. | Preserve the exact stem, alternate-stem order, and book row through selection; do not rebuild a 調候 pick solely by element. |
| **High** | `yinde/stems.py`: `xiangshen()`; `pipeline._compute()` | 扶抑 helper elements are called 相神 and justified by C11, although C11 concerns the character on which 成格 depends. The second correspondence row can contradict `unfavorable`. | Separate 格局相神 from 扶抑喜神. Remove C11 as proof of the current mapping and suppress unsupported second remedy rows. |
| **Medium** | `yinde/stems.py`: `instances_of()`, `pick_stem()`, `yongshen_stem()` | Hidden vault instances outrank visible 透干; same-character instance changes can escape review; the Day Master itself can become the 用神 instance. | Make visible/透干 and hidden/root roles explicit, flag every priority-driven instance change, and exclude the Day Master as its own 用神 instance. |
| **Medium** | `terrain.py`: `_month_tensioned()`; `resolver/formation.py`: `_combination_with_month()` | `Tensioned` omits 破 and is not 格局成敗; formation combination detection uses character presence rather than actual formed status. | Use resolved combination state and a cited month-formation rule, or retain these only as clearly named mechanical indicators. |
| **Medium** | `terrain.py`: `_balance_info()` and balance prompt | A 扶/抑/從/制 result is publicly labeled `通關 / 調候`; missing rows can falsely blame an unknown hour. | Include `school`, `path`, `rule`, and citation/review status in the tag. Distinguish hour-unknown from other unsettled causes. |
| **Medium** | `service.py`: `chart()` and public `remedy`; `yinde/tables.py`: `CORRESPONDENCE` | Traditional correspondences are converted into a personalized “remedy,” a step the supplied corpus says is not directly documented in the checked classics. | Rename as symbolic correspondence, remove any implied efficacy, and consider omitting colors/numbers from autonomous advice. |
| **Medium** | `resolver/resolve.py`: `_punishments()`, `_branch_pass()`; `reading.compose()` | Partial 三刑 omissions and loose half-frame terminology are not exposed clearly in the public reading, despite the guide’s broad interaction claim. | Document exact pool scope in the public output or implement the additional rules as separately cited school options. |
| **Medium** | `resolver/tables.py`: `STEM_GATE_KNOWN`; `reading.compose()` | The 戊癸 寅午戌 emendation can permit a public transformation statement without surfacing that three editions read 丙午戌. | Treat the emendation as an explicit house ruling/open candidate and carry its note into any transformation prose. |
| **Medium** | `terrain.py`: `compose_mirror()`; `service.py` module docs and fallback | Brief construction is outside the promised catch-all; fallback omits Stage 2 tags; service documentation denies outbound model calls that now exist. | Move the whole compose operation inside fail-safe handling, return deterministic tags independently of mirror success, and update service/guide documentation. |
| **Low** | `reading.py`: `DAY_MASTER`, `SOURCE` | 剛強/剛健 and 汪洋/通河 require witness collation; online transcription alone is not a critical edition. | Check the pinned `oldid` against a scan, record variants and text layer, and translate the verified wording. |
| **Low** | `yinde/tables.py`, `guard.py`, `pipeline.py` | Header rule-version text is stale; 調候-unverified often appears only in audit; hidden-stem validation does not establish canonical contents. | Align version metadata, make material unverified assumptions visible in disposition/review status, and validate hidden stems against a canonical table at the trusted boundary. |

## Recommended remediation order

1. **Apply N66 alone**, with escalation-index and terrain-disclosure tests.
2. **Stop false settled outputs:** transit failure must not mean rest; special formations must not be silently absent; unknown/unverified climate must be open.
3. **Bring Stage 4 and the guide into agreement**, then red-team every hard exclusion and required disclosure.
4. **Separate experimental `yinde` heuristics from cited classical rules.** In particular, repair 從格 dominance, F2/F4, exact 調候 stems, and 相神 terminology.
5. Only after those changes should the public page call the tags “locked,” the element a classical remedy, or the pipeline a faithful implementation of the 1–6 guide.