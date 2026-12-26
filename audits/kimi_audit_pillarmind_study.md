<!-- KIMI AUDIT: PILLARMIND-STUDY | model: kimi-k3.1-pro | finish_reason: stop | prompt_tokens: 7312 | completion_tokens: 27329 | total_tokens: 34641 -->

# Audit verdict: **not ready for the 120-row build or a “blind” Jensen Huang study**

Within the supplied files, the main problems are:

1. **No entry currently shown qualifies as edition-verified primary text.** The three `verified_primary` labels establish, at most, agreement with vendored `yinde/tables.py`.
2. **Unverified candidate rows can already generate remedies and conflict claims.**
3. **The deep-read script is not local-only:** it transmits chart material to `api.moonshot.ai`.
4. **No sealing protocol is implemented in the supplied code.** The default output is overwritten, and no pre-outcome manifest or hash is created.
5. **A seal cannot make an identity-known retrospective genuinely blind.** If the founder already knows Huang’s biography, that prior knowledge must be addressed explicitly.

Upstream `resolver` and `yinde` were not supplied, so their internal correctness cannot be certified here.

---

## 1. Code and classical-logic audit

### `study_env.py` and repository boundary

- **“Read-only” is descriptive, not enforced.** Python can import from—and potentially write through—the public worktree. There is no filesystem protection, commit assertion, clean-tree assertion, or source hash.
- **Results are not reproducible.** `pillarmind-kimi` can change between runs while the study continues to describe calculations as coming from one “verified” engine. Record the full commit, dirty-tree state, relevant file hashes, and dependency versions.
- **Import resolution is uncontrolled.** Mutating `sys.path` does not protect against `sys.modules` caching or same-named modules. In `dual_slot_yinde.py`, the public path can precede the private experiment directory and potentially shadow `tiaohou_table`.
- **The absolute path leaks local machine identity and layout** if source or logs are shared. Use a configurable local environment variable or private config file, not a hard-coded `C:\Users\...` path.
- **Zero Git remotes does not mean zero disclosure.** Cloud synchronization, backups, terminal history, issue reports, and the remote model API remain separate leakage channels.

### `experiments/tiaohou_table.py`

- **The verification label is overstated.**  
  `source="... (yinde/tables.py C4)"` is a secondary software source, not an edition scan. `commit d7fff7d` appears only in a comment and is not bound to any entry.
- **`甲/申` and `甲/戌` are especially mislabeled.** Both reuse a generic `三秋甲木` passage. That may be legitimate seasonal context, but it does not verify either month-specific prescription.
- **`primary_stems: tuple[str, ...]` is lossy.** It cannot distinguish:
  - an explicit sequence, `先丁後庚`;
  - joint use, `壬己並用`;
  - a fallback, `無壬用癸`;
  - a conditional assistant;
  - a prohibited or interfering stem;
  - `透干`, `出干`, `藏支`, `通根`, or mere unspecified mention.
- **A short quotation can amputate the rule.** Following sentences containing `無…出干者`, `水多`, `土旺`, `身弱`, `忌`, `不可`, branch requirements, or early/late-month distinctions may change the meaning completely.
- **`caveats` is free text and cannot protect the engine.** Nothing prevents an incomplete entry from being treated as a complete rule.
- **There is no schema validation.** A `verified_primary` entry could have no quote or source; duplicate seed keys silently overwrite one another; invalid stems or statuses are not rejected.
- **The frozen dataclass does not make the registry immutable:** `TIAOHOU_120` itself remains mutable.
- **`coverage_report()` counts assertions, not evidence.** Its current result would be 120 total / 3 “verified” / 5 candidates / 112 unevaluated, but that is not independent verification coverage.
- **Climate is not determined by six branches alone.** `EXTREME_SEASONS` is a review heuristic, not a classical finding that the other six branches need no 調候 analysis. Hot/dry or cold/wet cannot be inferred from month branch alone.

### `experiments/dual_slot_yinde.py`

#### Critical logic problems

- **Candidate entries actively affect output.** For `candidate_to_verify` rows, the code still:
  - creates a 調候 correspondence remedy;
  - chooses the first stem as the climate lead;
  - calculates `schools_diverge`.

  Candidate and unevaluated rows should be **non-operational**. Set remedies and school comparison to `not_computable`, rather than allowing a memory summary to drive output.

- **Unevaluated rows can look like “no conflict.”** With no `primary_stems`, `schools_diverge=False` can be misread as agreement. It should be tri-state: `true`, `false`, or `None/not_computable`.

- **The follower-gate “fix” does not actually replace the upstream follower decision.**  
  `fuyi_el`, stem, and path still come directly from `disp["yongshen"]`. The new gate is only attached as diagnostics. Thus an upstream follower result can survive even when the fixed gate says `not_triggered` or `open_tie`.

- **Open ties can still receive `verification_status="verified_rule".`**  
  `review_flag` incorporates `open_tie`, but `verification_status` checks only `disp["review_flag"]`.

- **A `candidate_follower` is not itself flagged for review.** A candidate 從格 determination requires more than the present weak/no-support/count test.

- **“Actual count” is not demonstrated.** `trace["tally"]` appears to be the heuristic strength tally, yet the gate calls its values `count` and ranks them as actual counts. If they are weighted scores, the output and threshold interpretation are mislabeled.

- **The gate remains structurally brittle.** Any hidden supporting stem vetoes follower status without assessing viability, rooting, transformation, void, or the relevant school’s conditions. It also does not establish 從財、從殺、從兒 or other subtypes.

#### Concrete runtime and interpretation bugs

- **Likely hour-unknown crash.** Both `fixed_follower_gate()` and `_stem_presence()` index `pillars[name]`/`pillars[pos]` for every position in `PILLAR_ORDER`, although `pillars` was deliberately filtered to existing positions. An absent hour pillar can therefore raise `KeyError`.

- **Day Master self-presence can false-satisfy a requirement.**  
  `_stem_presence()` searches the day stem like any other visible stem. If a row ever calls for another `甲` to appear in an `甲` Day Master chart, the Day Master itself will always be reported as satisfying `visible (day)`. It must be labeled `day_master_self`, not automatically counted as an independently available stem.

- **Presence is not fulfillment.** `visible/hidden/absent` does not assess `通根`, strength, combination, restraint, blockage, transformation, void treatment, or whether the text requires another stem to appear. The output should be named `raw_presence`, not treated as satisfaction of the prescription.

- **The conflict test is too narrow.** It compares only the first 調候 stem’s element with the 扶抑 element. It misses:
  - exact-stem disagreement within the same element;
  - a later jointly required stem;
  - alternatives and conditions;
  - the possibility that the two schools assign different functions without being contradictory.

- **The seasonal caveat is literally wrong in winter.** For `亥子丑`, it can still say that a “dry-earth caveat applies on hot/dry summer charts.” Summer heat/dryness also cannot be inferred solely from `巳午未`.

- **Possible correspondence lookup failure.** `_correspondence_row()` assumes `fuyi_el` is a valid key. An unresolved or `None` yongshen can cause `CORRESPONDENCE[element_key]` to fail.

- **The smoke test has no assertions and embeds real-looking birth data.** Exact dates, times, cities, and sex should not be source fixtures. Use synthetic or explicitly consented fixtures, and add actual regression tests.

- **The 調候 slot usually performs no classical evaluation.** For 112 unevaluated rows it merely returns an empty status. The documentation should not imply that a complete independent 調候 read has occurred.

### `experiments/classical_deep_read.py`

#### Privacy and identity

- **It is a remote study, notwithstanding the “local only” wording.** Chart material leaves the machine through the Moonshot API. That requires a separate consent and data-governance decision, especially for non-public persons.
- **`strip_identity()` is pseudonymization, not anonymization.**
  - Four Pillars, decade timing, `start_age`, and annual snapshots can collectively narrow or reconstruct a birth date.
  - Luck-direction information may reveal an input category even when `sex` is removed.
  - `chart_id` is unnecessary and may be linkable or reversible depending on its upstream construction.
  - Top-level allowlisting does not prove that nested values inside `worlds`, `escalations`, `candidates`, and similar fields contain no dates, locations, names, or raw-input metadata.
- **The payload needs recursive schema tests**, not only a docstring asserting that identity was stripped.
- **Command-line birth data leaks locally** through PowerShell history, process command lines, and possibly terminal logging. Prefer a permissioned local input file or interactive input for private persons.
- **No `.gitignore` or consent-binding implementation was supplied.** The claim that every output is safely ignored is therefore unverified.

#### Missing or misleading study data

- **Annual data is not explicitly preserved.** `strip_identity()` has special handling for `decade` but none for `annual`. Unless upstream embeds annual information in another allowlisted field, the model may be asked to discuss 2026/2027 without receiving their annual pillars. Add a test asserting the intended 2026 and 2027 structures are actually present and distinct.

- **July 1 is only a midyear snapshot.** It does not represent the entire year, especially around 立春 boundaries or a 大運 transition. Label it precisely and supply boundary candidates where relevant rather than calling it a complete annual read.

- **Natal material is apparently duplicated three times.** Send the natal map once and minimal, validated annual/decade deltas thereafter.

#### Output integrity

- **`_private_deep_read_latest.md` is overwritten on every run.** This directly undermines sealed blind reads and destroys prior versions.
- **`--out` bypasses all privacy conventions.** It can point outside `studies/`, into a public worktree, or to a non-private filename. The reasoning sidecar may likewise escape the intended ignore rule.
- **A truncated stream is still reported as “Done.”** `finish_reason=None`, `length`, or an interrupted stream must result in an explicit incomplete status, not a seemingly complete study.
- **The exact request body is not saved.** There is no auditable record of what the model actually saw.
- **The record lacks essential provenance:** canonical payload hash, system-prompt hash, resolver commit, table version, model parameters, timestamp, response completeness, and source-edition hashes.
- **Model citations remain unverified even if the model labels them “verified.”** No classical scans are supplied to the model. Every quotation must be treated as memory until independently checked.
- **“Do not contradict the field map” should not suppress upstream error reporting.** Better: keep pillars fixed for the interpretive exercise, but require internal inconsistencies or missing data to be reported separately.

---

## 2. Required schema for the 120-row 《窮通寶鑑》 table

### Replace one overloaded status with three separate states

- `text_status`:  
  `unsourced | secondary_transcribed | scan_transcribed | scan_double_checked | variants_unresolved`
- `applicability_status`:  
  `month_specific | seasonal_context_only | applicability_unresolved`
- `encoding_status`:  
  `unencoded | draft | reviewed_complete | reviewed_incomplete`

`engine_eligible` should be derived, not manually asserted. It must require month-specific applicability, double-checked text, reviewed encoding, and passing tests.

### Minimum entry structure

```text
TiaohouEntry
  row_id, row_version
  day_stem, month_branch
  solar_month_convention
  text_status, applicability_status, encoding_status

  witnesses[]
    work_title
    attribution_layer          # 原文 / named commentary / editorial table
    edition_title
    editor_or_commentator
    publisher, publication_year
    juan_or_volume
    chapter, section_title
    page_or_folio
    column_line_or_paragraph_locator
    source_type                # scan / printed edition / website / code table
    url, accessed_at
    local_scan_path
    scan_sha256

  base_passage
    witness_id
    diplomatic_text            # character-faithful transcription
    normalized_text            # punctuation/normalization shown separately
    passage_sha256
    normalization_notes

  variants[]
    witness_id
    variant_text
    locator
    substantive_effect
    resolution_status

  clauses[]
    clause_id
    source_text_sha256
    source_span_start, source_span_end
    kind                       # ordered / joint / fallback / conditional /
                               # required / prohibited / blocking / observation
    operator                   # SEQUENCE / AND / OR / NOT_APPLICABLE
    stems[]
      stem
      role                     # 主 / 佐 / fallback / 忌 / blocker / unspecified
      priority                 # only where text supports it
      presence                 # 透干 / 出干 / 藏支 / 通根 / 支見 /
                               # any / unspecified
      polarity                 # required / preferred / fallback /
                               # prohibited / blocking
    branch_requirements[]
    condition_text             # verbatim condition, always retained
    condition_ast              # optional; null when uncertain
    fallback_clause_id
    consequence_or_commentary_text

  unencoded_caveats
  transcription_review
    transcriber, transcribed_at
    independent_reviewer, reviewed_at
    disagreements
  encoding_review
    reviewer, reviewed_at
    completeness_attestation
  entry_sha256
```

Every machine-readable clause must point back to an exact text span. If the passage cannot yet be encoded without loss, retain the text and set `encoding_status="reviewed_incomplete"`; do not invent a simplified rule.

### Verification standard

1. **Freeze a legible edition witness locally and hash the scan.** A URL alone is insufficient because pages change.
2. **Transcribe the whole relevant passage**, including following sentences that alter conditions. Do not use ellipses to remove inconvenient qualifications.
3. **Separate original text, commentary, editorial punctuation, and modern summary tables.**
4. **Have a second reviewer compare the transcription character by character with the scan.** Record disagreements rather than silently resolving them.
5. **Collate another edition where available.** Variants must coexist; “verified against edition X” does not mean “the only authentic reading.”
6. **Verify applicability separately.** A genuine `三秋甲木` passage can be scan-verified while still being only seasonal context for `申` or `戌`.
7. **Review the structured encoding independently and test it.** Only then may it drive deterministic output.

### Missing nuance in the eight seed entries

The following are **collation targets, not replacement quotations certified without scans**:

| Row | What the current encoding loses or must check |
|---|---|
| **甲/酉** | At best this is secondary-code transcription. Verify the quoted sentence against a scan and preserve the continuation: any 丁庚/丙庚 relationships, 癸 interference, `無丁出干`-type branches, and 透/藏 requirements must be encoded if present, not assumed away. |
| **甲/申** | `三秋甲木…先丁後庚` is seasonal context, not a complete 申-month rule. Collate the 申-specific passage for the respective 丁、庚 roles and any conditional 壬 use or fallback. `("丁","庚")` cannot represent those distinctions. |
| **甲/戌** | The generic autumn passage is again insufficient. Check the 戌-specific text for condition-dependent treatment such as 土旺/木盛 and any 甲、丁、壬、癸 auxiliary roles. Do not reduce it to an unconditional 丁→庚 sequence. |
| **辛/午** | Common transmitted summaries describe a **relational joint use** of 壬、己—often summarized as `己無壬不濕，辛無己不生`—and 癸 as a fallback when 壬 is absent. If confirmed, `壬→己→癸` is wrong: 癸 is not merely third in line. “己 supports Metal” is also an inadequate account of the pair. |
| **丁/子** | Check for `甲為尊、庚為佐` and the relational idea of 庚劈甲引丁, rather than two independent ranked ingredients. Conditional 戊、癸 language such as `權宜取用` must remain conditional. “Dry/damp counterweights” does not capture this. |
| **辛/寅** | Verify the different functions of 己 as support and 壬 as the agent enabling 辛’s use, whether the text says 己壬並用, and whether 庚 is added as assistance. The question is not simply whether 己 or 壬 “leads” because spring Wood is rising. |
| **己/午** | `壬` is a significant red flag: common transmitted tables often give **癸、丙**, with language summarized as `調候不能無癸，土潤不能無丙`. Do not silently replace it from memory, but quarantine `("壬","丙")` until the scan and variants settle whether 壬 is genuine, alternate, or erroneous. |
| **丙/卯** | Do not treat 己 as an unconditional second climate stem merely because a summary table lists it. Collate the full prose for 壬’s role and conditions commonly summarized as 水多用戊制、身弱用印化, plus any absence/substitution clause. Explain 己 from the actual witness or leave it unresolved. |

Most importantly, **taking `primary_stems[0]` as a universal remedy is invalid even when the stem list is correct.**

---

## 3. Minimal sealing and SHA-256 protocol

### What the current design does—and does not—prove

No sealing implementation is visible in the supplied files. More fundamentally:

- A hash proves that bytes have not changed **relative to a retained hash**.
- A self-written local timestamp does **not** independently prove that the hash existed before outcomes were examined.
- A seal cannot erase prior biographical knowledge or prove researcher blindness.

### Protocol

1. **Use a random study ID.** Do not use a name, birth date, or upstream `chart_id`.
2. **Separate the identity vault from the study package.**
   - Private vault: identity, exact birth input, consent, source provenance, identity-to-study mapping.
   - Study package: minimum chart data required for analysis.
   - Neither the vault nor private chart payload belongs in a publicly shared manifest.
3. **Before outcome inspection, freeze and save:**
   - `preregistration.json`: research question, outcome cutoff, blindness mode, analyst attestation, comparison windows, alternative readings, uncertainties, and what would count as contrary or ambiguous;
   - canonical `analysis_input.json`;
   - the prompt and model parameters, if a model is used;
   - the immutable `blind_read.md`;
   - resolver/yinde commits, dirty state, file hashes, chart conventions, table-entry hashes, and edition scan hashes.
4. **Hash exact bytes.** Use UTF-8 and a specified JSON canonicalization; record each artifact’s relative path, byte length, and SHA-256.
5. **Create `blind_manifest.json` containing at least:**
   - `schema_version`, random `study_id`, `created_at_utc`;
   - `outcome_cutoff` and `blindness_mode`;
   - code/model/table provenance;
   - `analysis_input_sha256`, `prompt_sha256`;
   - **`pre_outcome_blind_read_sha256`**;
   - a cryptographically random 256-bit nonce.
6. **Hash the manifest itself** and store that value as the pre-outcome seal. Make the directory append-only/read-only and retain an independent append-only log or trusted timestamp if chronological proof will later matter. A local timestamp alone should be described as self-attested.
7. **Open outcomes only in a new directory.** Save public-record facts, exact dates, URLs, retrieval dates, and archived-source hashes. Create `post_outcome_comparison.md` with every preregistered item marked:
   - supported comparison;
   - ambiguous;
   - contrary;
   - not testable.
8. **Create a separate post-outcome manifest** referencing:
   - `pre_outcome_seal_sha256`;
   - `public_record_manifest_sha256`;
   - **`post_outcome_comparison_sha256`**.
9. **Never edit the blind artifact.** Corrections are new, dated appendices.
10. **Hashing is not encryption.** Keep private payloads encrypted/access-controlled. Do not publish a hash of predictable private content without a random commitment nonce; otherwise it can sometimes be used to confirm guesses. Public excerpts receive their own files, privacy review, and hashes—never by releasing the private manifest or reasoning log.

For Huang specifically, if the analyst already knows his life and NVIDIA’s history, call the work **“sealed identity-known retrospective”**. To claim a blind read, use an independent custodian/analyst who withholds identity and outcomes until the seal is complete.

---

## 4. Public-figure book excerpt standard

The proposed boundary is ethically well-intentioned, but **“nothing more or less” wrongly suggests completeness**, and “explain why things happened” invites causal hindsight.

Use this formulation instead:

> Publish only the minimum technically necessary material concerning reliably documented public activity. The excerpt is deliberately incomplete, is not a portrait of the person, and does not claim that BaZi caused, predicted, or explains the documented event.

### Concrete editorial rules

1. **Publish birth-data provenance and uncertainty.** If Huang’s birth hour is not supported by a reliable source, use `hour_known=False`; do not reverse-engineer an hour from corporate milestones.
2. **Whitelist content:** documented role changes, public decisions, speeches, interviews, and career milestones directly necessary to demonstrate the method.
3. **Exclude by default:** health, mortality, marriage, children, family inferences, private relationships, residence, undisclosed wealth, motives, mental states, scandal, and any purported discovery of nonpublic facts.
4. **Do not equate NVIDIA’s entire history with Huang’s personal destiny.** Use only public events connected to his documented role, and avoid stock-price or personal-wealth readings.
5. **Label five different evidentiary layers:**
   - deterministic calculation;
   - edition-verified classical text;
   - analyst interpretation;
   - independently sourced public-record fact;
   - post-outcome comparison.
6. **Use noncausal language.** Prefer “was compared with” or “offered one interpretive analogy” over “produced,” “made him,” “destined,” “explains,” or “proved.”
7. **Define “resonance” as an interpretive resemblance, not an empirical effect.** Otherwise omit the word.
8. **Include negative space:** contrary windows, neutral periods, competing structural readings, uncertain birth data, and ordinary historical explanations such as markets, technology, colleagues, decisions, and timing.
9. **Do not retrofit rules or select only impressive matches.** State how the figure and comparison windows were selected and whether the work was genuinely blind or identity-known.
10. **No moral verdicts or character diagnosis.** Technical descriptions must not become coded claims that someone is ruthless, virtuous, dishonest, visionary by nature, or deserving of success.
11. **No future event, corporate-performance, investment, medical, legal, or mortality predictions.**
12. **Require final source, privacy, and hindsight review.** Model-generated prose or private reasoning is research material, not publishable evidence.

A suitable comparison sentence is:

> “The sealed worksheet identified **X** as one of several competing structural readings. The public record separately documents **Y** on **[date/source]**. Their juxtaposition illustrates how this interpretive framework was applied; it does not establish causation or predictive validity, and the alternative reading **Z** remains unresolved.”

---

## 5. Prioritized actions

### P0 — Stop misleading output immediately

1. **Disable remedies and school-conflict conclusions for all candidate, seasonal-only, and unevaluated 調候 rows.**
2. **Reclassify the three `verified_primary` entries** as secondary transcriptions; mark `甲/申` and `甲/戌` as seasonal context pending month-specific verification.
3. **Quarantine `己/午`’s 壬 and all other uncertain memory summaries** rather than silently correcting them.
4. **Do not describe the deep-read script as local-only.** Suspend remote transmission for private persons until explicit consent and payload review exist.

### P1 — Build the evidence and execution foundation

5. **Implement the edition/witness/clause schema and validator.** Pilot it on the eight existing entries with independent scan review before populating the remaining 112.
6. **Pin the mathematical environment:** full commits, dirty-state checks, source hashes, controlled imports, and saved dependency metadata.
7. **Repair and test `dual_slot_yinde.py`:**
   - hour-unknown handling;
   - Day-Master self-presence;
   - open-tie status propagation;
   - actual upstream/fixed-gate consistency;
   - tri-state school comparison;
   - unresolved-element handling;
   - season-specific caveats;
   - no candidate-derived remedies.
8. **Repair `classical_deep_read.py`:**
   - explicit annual extraction and payload assertions;
   - midyear snapshot labeling and transition handling;
   - recursive identity-leak tests;
   - removal of unnecessary `chart_id` and duplicated natal data;
   - enforced private output root;
   - create-new/no-overwrite output;
   - saved request body and provenance;
   - incomplete-stream detection.
9. **Replace smoke printing with real tests**, including candidate non-operation, unevaluated `not_computable`, open ties, missing hour, and the 2026/2027 payload distinction.

### P2 — Only then conduct the Huang study

10. **Implement the two-stage seal and post-outcome ledger first.**
11. **Document Huang’s birth-data quality and choose an honest blindness mode.** Use a custodian/independent blind analyst if “blind” is to be claimed.
12. **Seal the structural read before opening the curated public-record comparison.** Then include ambiguous and contrary results.
13. **Run a separate editorial promotion review.** Nothing from the private study, model reasoning, or unverified 調候 registry should enter the book or public engine automatically.