<!-- KIMI AUDIT: FINAL TRACK B+C | model: kimi-k3.1-pro | finish_reason: stop | prompt_tokens: 7439 | completion_tokens: 20048 | total_tokens: 27487 -->

## Final verdict

*Read-only static audit: I did not execute the tests, inspect the full re-vendored tree, reproduce the seal, or open the public-record links.*

| Artifact | Verdict | Release decision |
|---|---|---|
| **B1 — follower/F5 patch** | **Pass-with-conditions** | **HOLD push/merge** pending runtime and edge-contract checks |
| **B2 — coverage report** | **Pass** | Honest research-only status; no eligibility upgrade |
| **C1 — post-outcome comparison** | **Pass-with-conditions** | Sound internally, but clarify the two `ambiguous` classifications before external reuse |
| **C2 — book excerpt draft** | **Pass-with-conditions** | **DO NOT PUBLISH** before the editorial corrections and human gates below |

**Overall: Pass-with-conditions. Both the code branch and book excerpt remain on hold.**

## B1 — `pillarmind-yinde`

### What is correct

- **The dominance bug is fixed.** `dominant` remains ordered by `HONGFAN_ORDER`; taking the maximum tally and then the first maximum preserves:
  - higher count first, so **4 beats 3** regardless of洪範 order;
  - `HONGFAN_ORDER` as the tie-breaker when counts are equal.
- **SP-13 is preserved:** the nested `for branch in hidden_stems:` / hidden-stem support loop remains intact.
- The `present` pillar list and missing-`day` guard are reasonable defensive improvements. The missing-hour test exercises the former `PILLAR_ORDER` KeyError path within `follower_gate`.
- **The stated F5 case is fixed:** `choose.py` records the first調候 pick as `preferred_stem`, and `pipeline.py` bypasses the generic element-to-stem scan. Consequently, an earlier visible `丙` cannot replace the preferred `丁` in the `甲/酉` regression case.
- The integration test properly checks the balanced precondition, `F5-調候` routing, fire element, and exact `丁` output. The tests contain no randomness, clock, network, or unordered-set dependence.

### Remaining conditions

1. **`tiaohou["pick"]` is not validated.** Missing, `None`, or empty picks still raise rather than failing closed with a useful audit message. This is partly pre-existing, but remains release-relevant.
2. **Multi-pick semantics need an explicit contract.** The patch silently defines “first pick wins.” It also bypasses any presence checks, fallback behavior, flags, or audit side effects that `yongshen_stem()` might otherwise perform. In particular, specify what happens when the first preferred stem is absent but a later pick is present.
3. **Missing-hour coverage is incomplete.** The test covers only `follower_gate`, not the complete F5/pipeline/`xiangshen` path without an hour pillar.
4. **Audit wording is slightly too strong.**  
   `F5-調候 exact stem preserved` should preferably become something like:
   > `F5-調候: selected first ordered pick 丁 from [丁, 丙]; generic stem scan bypassed`
   
   If presence or fallback checks are intentionally skipped, that should be explicit rather than implied by “preserved.”
5. Add a regression where **support occurs only in a non-main hidden stem**, proving SP-13 still blocks the gate. A non-F5 regression would also help prove that `preferred_stem` has not altered other rules.

The tests are deterministic by construction, but **no test-run or CI evidence is supplied**, so passage cannot yet be certified. The `甲/酉` test is an algorithm fixture, not evidence that its classical row is scan-verified.

**Merge verdict: HOLD.** The core algorithm is sound; the hold concerns verification and unspecified F5 edge behavior, not a demonstrated failure of the dominance fix.

## B2 — `tiaohou_table.coverage_report()`

The report is internally consistent and appropriately conservative:

- Every status dimension sums to **120**.
- `engine_eligible = 0`.
- `scan_double_checked = 0` and `scan_transcribed = 0`.
- The **119 secondary/draft** rows and **one unsourced/unencoded/applicability-unresolved** slot reconcile correctly.
- No supplied artifact claims scan-double-checked status; C1/C2 expressly disclose the opposite.

Keeping the 119 Wikisource transcriptions as `secondary_transcribed`/`draft` is honest and safe **provided consumers actually enforce the engine-eligibility gate**. `month_specific` is an applicability classification, not evidence of textual verification.

The aggregate JSON alone cannot independently prove that the single unsourced key is specifically `乙_丑`; that requires the row-level registry. Also, the defensible provenance statement is **“no printed-edition scan located in the searched repositories,”** not an absolute proof that none exists anywhere.

## C1 — `post_outcome_comparison.md`

Strengths:

- Every verdict uses one of the four permitted states.
- The document discloses retrospective identity knowledge, unknown hour, self-attested sealing, pending public-record verification, and the fixed `07-01` snapshot scope.
- It contains no claim of causation or predictive validation.
- **No listed escalation is dropped:** `E-21`, `E-18-scope`, `E-23-scope`, `N25`, `N50`, `E-19`, `正財格` versus `從財`, `A1/U11`, and the `刑寅巳申` omission all remain visible.
- Exact November–December timing and 2027 are correctly treated as `not testable`.

The only material weakness is **rows 1–2**. Calling them `ambiguous` is defensible only if the rubric expressly permits non-evidentiary structural analogy. If it is strictly an outcome-testing rubric, their own rationales—no predicted corporate events/hearings and no November monthly reading—make **`not testable` the cleaner classification**.

Thus there is no concealed hindsight bias, but there is residual **post-hoc analogy risk**. Before external reuse, either:

- downgrade those two rows to `not testable` and move the analogies into a separate retrospective note; or
- state expressly that `ambiguous` here means “retrospective analogy with multiple ordinary readings, zero evidentiary weight,” not a near-hit.

## C2 — book excerpt draft

The draft substantially satisfies the editorial framework:

- Birth-hour uncertainty and `sealed_identity_known_retrospective` are explicit.
- Only public corporate-role and congressional-appearance material is substantively included.
- There are no substantive private/family/health/mortality/wealth/stock/motive/moral-verdict claims; technical `財` terminology does not violate that exclusion.
- All five evidentiary layers are explicitly labeled.
- The 2027 material is framed as structural contrast, not prediction.
- Negative space, ordinary explanations, four-link verification, and the human editorial gate are present.

### Required tightening before publication

1. **Do not call unverified events facts.**  
   **“Layer 4 — Public-Record Fact”** is premature while verification is pending. Use:
   > **“Layer 4 — Public-Record Claims Transcribed in the Study File (Pending Independent Verification)”**
   
   Apply the same caution to “Documented” in the scope section and “The public record separately records” in the template statement.

2. **Make the retrospective nature of the analogies explicit.**  
   Sentences such as **“Reversal/tension is one interpretive analogy…”** and **“Formal congressional oversight provides a structural analogy…”** should say that these are post-hoc, non-evidentiary analogies. The corresponding `ambiguous` labels require the same resolution as C1.

3. **Tighten the template comparison statement.**  
   Replace **“Their juxtaposition illustrates how this interpretive framework was applied”** with wording such as:
   > “This retrospective juxtaposition illustrates the worksheet’s structure only; it is not an outcome test and carries no causal, evidentiary, or predictive weight.”

4. **Complete birth-data provenance.**  
   “Publicly reported date `1963-02-17`” should name the source or be marked not independently verified for this draft.

5. **Avoid asserting unverified event-specific ordinary causes.**  
   The statement that governance, shareholder expectations, policy, and timing “explain why” the events occur should instead call them **ordinary explanatory candidates requiring historical investigation**, without assigning motives or causes.

## Remaining human gates

### Before pushing or merging `fix/yinde-revendor-follower-tiaohou`

1. A maintainer verifies the re-vendored source commit/checksums and confirms that the complete worktree diff contains no unintended changes.
2. Run the new tests and full suite in a clean environment; retain CI/output evidence.
3. Resolve and test the ordered-pick, absent-stem, empty-pick, and missing-hour F5 behavior; add the hidden-stem SP-13 regression.
4. Obtain code and classical-rule review. Only then push the branch and open a PR toward `feat/energy-exchange`; merge after CI/reviewer approval, with no direct push to `main`.

### Before publishing any excerpt

1. The operator independently verifies all four primary URLs, dates, titles, and exact wording. Failed verification requires correction or removal of every dependent comparison—not merely another disclaimer.
2. Verify the birth-date source and reproduce the seal/calculation provenance; retain the limitations of the self-attested clock and known-identity retrospective mode.
3. A classical-text editor either scan-verifies the `辛/寅` witness or removes any analytical reliance on it; `engine_eligible` must remain false meanwhile.
4. A human editor approves the revised rubric labels and completes privacy, defamation, source, and hindsight review. Only after that sign-off may the **DRAFT — NOT APPROVED FOR PUBLICATION** designation be removed.