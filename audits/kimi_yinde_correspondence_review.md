<!-- KIMI YINDE CORRESPONDENCE REVIEW | model: kimi-k3.1-pro | finish_reason: stop | prompt_tokens: 903 | completion_tokens: 9125 | total_tokens: 10028 -->

### 1. Why the recommendations disagree

They use different selection criteria, not different Five-Element correspondence tables.

- **Current F1: `扶抑`／structure.** With `午` Fire in command and two `巳`, the chart has strong Fire/`官殺`. F1 therefore reasons: weak `辛` → use `印（土）` to transform Fire and support Metal (`化官殺、生身`), then use `比劫（金）` to assist the Day Master. That produces **Earth/Center + Metal/West**. `殺印相生` is a possible structural interpretation, but the safer description is `官殺偏旺，取印化之、比劫助身`; the strength score alone does not establish a completed `殺印相生格`.
- **Earlier answer: `調候`.** It prioritizes the summer climate: `巳巳午` make the chart hot, with a strong tendency toward dryness. Water (`水`) cools and moistens (`解暑、潤燥、制火`), while Metal supports `辛`. That produces **Water/North + Metal/West**.
- **The dry-Earth objection.** Earth is not automatically wrong: `印土` can genuinely mediate Fire→Earth→Metal. But in a hot, dry chart, additional Earth may be judged `燥土`, poorly suited to supporting Metal, and `土克水` can further constrain Water. Here `癸（食神）` is exposed but **unrooted** and sits on `巳`; its presence does not prove that the climate problem is already solved.

Two audit corrections: if `比肩` refers to `庚`, that is incorrect—`庚` is `劫財` for `辛`; `酉` containing `辛` supplies the `比肩` root. Also, `相神` in proper structure theory is not merely a generic “second-favorite element.”

### 2. Which pairing is classically stronger?

There is **no school-free winner**.

- Under a declared **`調候`-first** reading, **Water has the stronger prima facie priority** for `辛` in `午` month, especially with this chart’s concentrated Fire and rootless `癸`. Earth should not be presented as an unconditional sole primary remedy without addressing dryness and Water.
- Under **`扶抑`／structure**, Earth + Metal remains coherent, but conditional: Earth must actually perform `化官殺、生金`, rather than merely aggravating `燥`.
- Neither pairing should be advertised as the unique verbatim conclusion of 《窮通寶鑑》. Common 《窮通寶鑑》-derived tables for `辛金午月` include stem-level candidates such as **`壬、己、癸`**, not simply “Water + Metal.” Exact wording and ordering must be checked against the edition being implemented. Thus the earlier North + West answer is best described as a **調候–扶抑 synthesis**, not a self-authenticating classical quotation.

**Best audit output:** show both transparently:

- `扶抑用神`：Earth/Metal candidate, with its `官殺—印—比劫` rationale and dryness caveat.
- `調候用神`：Water candidate, specifying stem-level evidence where available and noting that chart `癸` is unrooted.

With the present missing lookup, the current Earth-first result should remain **provisional**, not settled doctrine.

### 3. Recommended `pillarmind-yinde` architecture

1. **Calculate independently on every chart.** Do not restrict `調候` to balanced/F5 charts. Keep separate fields such as:
   - `fuyi_yongshen` (`扶抑用神`)
   - `tiaohou_yongshen` (`調候用神`)
   - optional `geju_structural_note` (`格局／相神`)
   
   Each should carry `school`, `source`, `rule_id`, `verification_status`, `rationale`, and `caveats`.

2. **Treat `巳午未` and `亥子丑` as mandatory climate-review triggers, not automatic proof of extremity.** Summer does not always mean “add Water,” nor winter “add Fire”; combinations, roots, and the whole chart still matter.

3. **No unconditional override of F1–F4.** A declared 《窮通寶鑑》-style `調候為先` policy may give climate priority when its conditions are met, but that is a school/editorial precedence rule, not a universal law of `子平`. Where the methods conflict, expose the conflict rather than blending it silently.

4. **Missing data must block false certainty.** If the relevant `調候` row is absent, return `tiaohou_status = "not_evaluated"`, retain `review_flag=true`, and label any single remedy provisional. Do not let `None` silently make F1 look comprehensive.

5. **Separate interpretation from presentation.** If one headline `"remedy"` is commercially necessary, add `selected_by` and `display_policy`; ideally derive colors/directions from a separate `remedies[]` array rather than collapsing both schools into one row.

### 4. Honesty note on correspondences

Present these as **traditional symbolic Five-Element correspondences** (`五行取象`), not measurable treatments or guarantees. Water–black–North, Metal–white–West, and Earth–yellow–Center are conventional correspondences; **1/6, 2/7, 3/8, 4/9, 5/10** are conventionally explained through `河圖` `生數／成數` pairings. They are not thereby universally binding BaZi “lucky numbers.”

Indigo, deep navy, teal, ochre, metallic finishes, and similar palette refinements should be labeled **modern editorial mappings**. Every recommendation should state **which school selected the element**, and must not promise medical improvement, wealth, safety, or other real-world efficacy.