# Da Vinci Study Folio — Study #1 — Donald Trump (Public-Figure Benchmark)

> **Private Research Notebook (Layers 7–10)** — Structural timing hypotheses and open questions only. Zero moral, medical, mortality, legal, or financial verdicts. Ordinary historical and institutional causes always carry full weight.

## Folio Metadata & Honesty Label

- **Schema:** `pillarmind.davinci-folio/v1`
- **Honesty Label:** `sealed_identity_known_mixed_prospective` (`identity_known=true`, `LLM_recognition_unresolved`)
- **Outcome Cutoff (UTC):** `2026-12-30T00:00:00+00:00`
- **Engine Commit:** `f7b04784bd61935224c7febc9f8ec5a968040252` (`dirty=False`)

---

## Layer 7 — Separate Provenance & Hour Ablation

### Birth-Data Provenance (kept separate from textual witnesses)

- **Local birth input:** `1946-06-14 10:54:00` (`America/New_York`, sex=`male`, `hour_known_input=True`)
- **Source class:** `secondary_astrotheme`
- **Source note:** 1946-06-14 10:54 EDT (14:54 UTC; 09:54 local standard time after N70 DST removal) from Astrotheme secondary database — not a primary birth-certificate scan.

### Classical Textual Witness Provenance (`《窮通寶鑑》`)

- **Slot:** `己/午`
- **text_status:** `secondary_transcribed` | **applicability_status:** `seasonal_context_only` | **encoding_status:** `draft` | **engine_eligible:** `False`
- **Caveat:** Draft from frozen Chinese Wikisource 三夏己土 seasonal passage; printed-scan double-check still owed.

### `hour_known=true` vs. `hour_known=false` Side-by-Side

- **With hour (working 4-pillar chart):** `{'natal.year': '丙戌', 'natal.month': '甲午', 'natal.day': '己未', 'natal.hour': '己巳'}`
- **Without hour (3-pillar baseline):** `{'natal.year': '丙戌', 'natal.month': '甲午', 'natal.day': '己未'}`

**Differences when the hour pillar is removed:**

- **`branch_combinations`:** `{"only_with_hour": ["三會 巳午未 [natal.hour+natal.month+natal.day] (FORMED, lock=LOCKED_FULL, trans=none (三合/三會 lock is LOCKED_FULL, not TRANSFORMED; 0.1c U6))"], "only_without_hour": ["六合 午未 [natal.month+natal.day] (FORMED, lock=LOCKED_FULL, trans=ESCALATED)"]}`
- **`escalations`:** `{"only_with_hour": [], "only_without_hour": ["U5@六合 午未 [natal.month+natal.day]@natal"]}`
- **`formation_proposed`:** `{"with_hour": {"token": "ESCALATED", "pending": "ESCALATED: a combination (會) with the month branch may change the formation (ch. 10; N25 open case)"}, "without_hour": {"token": "UNDETERMINED", "candidates": ["偏印格", "ESCALATED: a combination (會) with the month branch may change the formation (ch. 10; N25 open case)"], "note": "hour unknown: the hour stem decides (N50)"}}`
- **`fuyi_verification_status`:** `{"with_hour": "verified_rule", "without_hour": "open_hour_unknown"}`

---

## Layer 8 — Multi-School Structural Claim Ledger

| Claim ID | School | Category | Summary | Gate / Status | Hour-Dep? | Scope |
|---|---|---|---|---|---|---|
| `CLM-FORMATION` | 《子平真詮》 / resolver | `month_command_formation` | Month Command=午; status=ESCALATED; combos=['三會 巳午未'] | `ESCALATED: a combination (會) with the month branch may change the formation (ch. 10; N25 open case)` | yes | `structural_hypothesis_only` |
| `CLM-SPECIAL-GATE` | 《子平真詮》 / Patch 3 | `special_formation_gate` | Patch 3 special-formation criteria (not ruled) | `ESCALATED` | no | `open_escalation` |
| `CLM-BRANCH_COMBINATION-1` | resolver interaction rules | `branch_combination` | 三會 巳午未 [natal.hour+natal.month+natal.day] (FORMED, lock=LOCKED_FULL, trans=none (三合/三會 lock is LOCKED_FULL, not TRANSFORMED; 0.1c U6)) | `DECLARED_RULE` | yes | `structural_mechanism_not_event` |
| `CLM-STEM_COMBINATION-1` | resolver interaction rules | `stem_combination` | 五合 甲己 (COMBINED, gate=MET) | `DECLARED_RULE` | no | `structural_mechanism_not_event` |
| `CLM-DESTRUCTION-1` | resolver interaction rules | `destruction` | 破 戌未 (ELIMINATED) | `DECLARED_RULE` | no | `structural_mechanism_not_event` |
| `CLM-FUYI` | 扶抑 (yinde step2-v6) | `fuyi_yongshen` | strength={'day_master': '己土', 'month_branch': '午', 'score': 7.0, 'verdict': 'strong'}, element=metal, stem=辛, rule=F4 | `verified_rule` | yes | `declared_rule` |
| `CLM-TIAOHOU` | 調候 (《窮通寶鑑》 registry) | `tiaohou_yongshen` | 己/午 (summer); text_status=secondary_transcribed; applicability=seasonal_context_only | `NON_OPERATIONAL` | no | `diagnostic_only_until_scan_verified` |

---

## Layer 9 — Full `節`-to-`節` Atlas (36 Intervals, 4-pillar (secondary hour))

- **Partition:** `10` retrospective | `1` active_boundary | `25` prospective
- **Quiet / null windows (no active friction tokens or escalations):** `0` of `36`
- *Exact `節` timestamps are computed in UTC from `lunar_python` (converted from UTC+8 CST) and sampled at each interval midpoint.*

| ID | `節` | Start (UTC) | End (UTC) | Class | Decade / Yr / Mo | Branch Combos | Stem Combos | Clashes / Harms / Destr / Punish | Escalations | Quiet? |
|---|---|---|---|---|---|---|---|---|---|---|
| `T00` | 立春 | `2026-02-03T20:02` | `2026-03-05T13:59` | `retrospective` | `壬寅 / 丙午 / 庚寅` | 三合 寅午戌 [decade+annual+natal.year] (FORMED, lock=LOCKED_FULL, trans=none (三合/三會 lock is LOCKED_FULL, not TRANSFORMED; 0.1c U6)); 三會 巳午未 [natal.hour+natal.month+natal.day] (FORMED, lock=LOCKED_FULL, trans=none (三合/三會 lock is LOCKED_FULL, not TRANSFORMED; 0.1c U6)) | 五合 甲己 (COMBINED, gate=ESCALATED) | 害 寅巳 (ESCALATED: ['as counted', 'NOT_FIRING']); 破 戌未 (ELIMINATED); 自刑 午午 (ELIMINATED) | E-23-scope@害 寅巳; gate@五合 甲己 | no |
| `T01` | 驚蟄 | `2026-03-05T13:59` | `2026-04-04T18:40` | `retrospective` | `壬寅 / 丙午 / 辛卯` | 三合 寅午戌 [decade+annual+natal.year] (FORMED, lock=LOCKED_FULL, trans=none (三合/三會 lock is LOCKED_FULL, not TRANSFORMED; 0.1c U6)); 三會 巳午未 [natal.hour+natal.month+natal.day] (FORMED, lock=LOCKED_FULL, trans=none (三合/三會 lock is LOCKED_FULL, not TRANSFORMED; 0.1c U6)) | 五合 丙辛 (ESCALATED, gate=NOT_MET); 五合 甲己 (COMBINED, gate=ESCALATED) | 害 寅巳 (ELIMINATED); 破 午卯 (ESCALATED: ['as counted', 'NOT_FIRING']); 破 戌未 (ELIMINATED); 自刑 午午 (ELIMINATED) | E-21@五合 丙辛; E-23-scope@破 午卯; gate@五合 甲己 | no |
| `T02` | 清明 | `2026-04-04T18:40` | `2026-05-05T11:48` | `retrospective` | `壬寅 / 丙午 / 壬辰` | 三合 寅午戌 [decade+annual+natal.year] (FORMED, lock=LOCKED_FULL, trans=none (三合/三會 lock is LOCKED_FULL, not TRANSFORMED; 0.1c U6)); 三會 巳午未 [natal.hour+natal.month+natal.day] (FORMED, lock=LOCKED_FULL, trans=none (三合/三會 lock is LOCKED_FULL, not TRANSFORMED; 0.1c U6)) | 五合 甲己 (COMBINED, gate=MET) | 沖 辰戌 (ELIMINATED); 害 寅巳 (ELIMINATED); 破 戌未 (ELIMINATED); 自刑 午午 (ELIMINATED) | — | no |
| `T03` | 立夏 | `2026-05-05T11:48` | `2026-06-05T15:48` | `retrospective` | `壬寅 / 丙午 / 癸巳` | 三合 寅午戌 [decade+annual+natal.year] (FORMED, lock=LOCKED_FULL, trans=none (三合/三會 lock is LOCKED_FULL, not TRANSFORMED; 0.1c U6)); 三會 巳午未 [natal.hour+natal.month+natal.day] (FORMED, lock=LOCKED_FULL, trans=none (三合/三會 lock is LOCKED_FULL, not TRANSFORMED; 0.1c U6)) | 五合 甲己 (COMBINED, gate=ESCALATED) | 害 寅巳 (ESCALATED: ['as counted', 'NOT_FIRING']); 破 戌未 (ELIMINATED); 自刑 午午 (ELIMINATED) | E-23-scope@害 寅巳; gate@五合 甲己 | no |
| `T04` | 芒種 | `2026-06-05T15:48` | `2026-07-07T01:56` | `retrospective` | `壬寅 / 丙午 / 甲午` | 三合 寅午戌 [decade+annual+natal.year] (FORMED, lock=LOCKED_FULL, trans=none (三合/三會 lock is LOCKED_FULL, not TRANSFORMED; 0.1c U6)); 三會 巳午未 [natal.hour+natal.month+natal.day] (FORMED, lock=LOCKED_FULL, trans=none (三合/三會 lock is LOCKED_FULL, not TRANSFORMED; 0.1c U6)) | 五合 甲己 (ESCALATED, gate=UNDETERMINED (有戊字間之 not evaluable: no single natal combining pair)) | 害 寅巳 (ELIMINATED); 破 戌未 (ELIMINATED); 自刑 午午 (ELIMINATED) | E-21@五合 甲己 | no |
| `T05` | 小暑 | `2026-07-07T01:56` | `2026-08-07T11:42` | `retrospective` | `壬寅 / 丙午 / 乙未` | 三合 寅午戌 [decade+annual+natal.year] (FORMED, lock=LOCKED_FULL, trans=none (三合/三會 lock is LOCKED_FULL, not TRANSFORMED; 0.1c U6)); 三會 巳午未 [natal.hour+natal.month+natal.day] (FORMED, lock=LOCKED_FULL, trans=none (三合/三會 lock is LOCKED_FULL, not TRANSFORMED; 0.1c U6)) | 五合 甲己 (COMBINED, gate=MET) | 害 寅巳 (ELIMINATED); 破 戌未 (ESCALATED: ['as counted', 'NOT_FIRING']); 自刑 午午 (ELIMINATED) | E-23-scope@破 戌未 | no |
| `T06` | 立秋 | `2026-08-07T11:42` | `2026-09-07T14:41` | `retrospective` | `壬寅 / 丙午 / 丙申` | 三合 寅午戌 [decade+annual+natal.year] (FORMED, lock=LOCKED_FULL, trans=none (三合/三會 lock is LOCKED_FULL, not TRANSFORMED; 0.1c U6)); 三會 巳午未 [natal.hour+natal.month+natal.day] (FORMED, lock=LOCKED_FULL, trans=none (三合/三會 lock is LOCKED_FULL, not TRANSFORMED; 0.1c U6)) | 五合 甲己 (COMBINED, gate=ESCALATED) | 沖 寅申 (ELIMINATED); 害 寅巳 (ELIMINATED); 破 戌未 (ELIMINATED); 破 申巳 (ELIMINATED); 刑 寅巳申 (ELIMINATED); 自刑 午午 (ELIMINATED) | gate@五合 甲己 | no |
| `T07` | 白露 | `2026-09-07T14:41` | `2026-10-08T06:29` | `retrospective` | `壬寅 / 丙午 / 丁酉` | 三合 寅午戌 [decade+annual+natal.year] (FORMED, lock=LOCKED_FULL, trans=none (三合/三會 lock is LOCKED_FULL, not TRANSFORMED; 0.1c U6)); 三會 巳午未 [natal.hour+natal.month+natal.day] (FORMED, lock=LOCKED_FULL, trans=none (三合/三會 lock is LOCKED_FULL, not TRANSFORMED; 0.1c U6)) | 五合 丁壬 (ESCALATED, gate=NOT_MET); 五合 甲己 (COMBINED, gate=ESCALATED) | 害 寅巳 (ELIMINATED); 害 酉戌 (ELIMINATED); 破 戌未 (ELIMINATED); 自刑 午午 (ELIMINATED) | E-21@五合 丁壬; gate@五合 甲己 | no |
| `T08` | 寒露 | `2026-10-08T06:29` | `2026-11-07T09:52` | `retrospective` | `壬寅 / 丙午 / 戊戌` | 三合 寅午戌 [decade+annual+natal.year] (FORMED, lock=LOCKED_FULL, trans=none (三合/三會 lock is LOCKED_FULL, not TRANSFORMED; 0.1c U6)); 三會 巳午未 [natal.hour+natal.month+natal.day] (FORMED, lock=LOCKED_FULL, trans=none (三合/三會 lock is LOCKED_FULL, not TRANSFORMED; 0.1c U6)) | 五合 甲己 (COMBINED, gate=MET) | 害 寅巳 (ELIMINATED); 破 戌未 (ESCALATED: ['as counted', 'NOT_FIRING']); 自刑 午午 (ELIMINATED) | E-23-scope@破 戌未 | no |
| `T09` | 立冬 | `2026-11-07T09:52` | `2026-12-07T02:52` | `retrospective` | `壬寅 / 丙午 / 己亥` | 三合 寅午戌 [decade+annual+natal.year] (FORMED, lock=LOCKED_FULL, trans=none (三合/三會 lock is LOCKED_FULL, not TRANSFORMED; 0.1c U6)); 三會 巳午未 [natal.hour+natal.month+natal.day] (FORMED, lock=LOCKED_FULL, trans=none (三合/三會 lock is LOCKED_FULL, not TRANSFORMED; 0.1c U6)) | 五合 甲己 (ESCALATED, gate=ESCALATED) | 沖 巳亥 (ELIMINATED); 害 寅巳 (ELIMINATED); 破 寅亥 (ELIMINATED); 破 戌未 (ELIMINATED); 自刑 午午 (ELIMINATED) | E-21@五合 甲己; gate@五合 甲己 | no |
| `T10` | 大雪 | `2026-12-07T02:52` | `2027-01-05T14:09` | `active_boundary` | `壬寅 / 丙午 / 庚子` | 三合 寅午戌 [decade+annual+natal.year] (FORMED, lock=LOCKED_FULL, trans=none (三合/三會 lock is LOCKED_FULL, not TRANSFORMED; 0.1c U6)); 三會 巳午未 [natal.hour+natal.month+natal.day] (FORMED, lock=LOCKED_FULL, trans=none (三合/三會 lock is LOCKED_FULL, not TRANSFORMED; 0.1c U6)) | 五合 甲己 (COMBINED, gate=ESCALATED) | 沖 子午 (ELIMINATED); 害 子未 (ELIMINATED); 害 寅巳 (ELIMINATED); 破 戌未 (ELIMINATED); 自刑 午午 (ELIMINATED) | gate@五合 甲己 | no |
| `T11` | 小寒 | `2027-01-05T14:09` | `2027-02-04T01:46` | `prospective` | `壬寅 / 丙午 / 辛丑` | 三合 寅午戌 [decade+annual+natal.year] (FORMED, lock=LOCKED_FULL, trans=none (三合/三會 lock is LOCKED_FULL, not TRANSFORMED; 0.1c U6)); 三會 巳午未 [natal.hour+natal.month+natal.day] (FORMED, lock=LOCKED_FULL, trans=none (三合/三會 lock is LOCKED_FULL, not TRANSFORMED; 0.1c U6)) | 五合 丙辛 (ESCALATED, gate=NOT_MET); 五合 甲己 (COMBINED, gate=MET) | 沖 丑未 (ELIMINATED); 害 丑午 (ESCALATED: ['as counted', 'NOT_FIRING']); 害 寅巳 (ELIMINATED); 破 戌未 (ELIMINATED); 刑 丑戌未 (ELIMINATED); 自刑 午午 (ELIMINATED) | E-21@五合 丙辛; E-23-scope@害 丑午 | no |
| `T12` | 立春 | `2027-02-04T01:46` | `2027-03-05T19:39` | `prospective` | `壬寅 / 丁未 / 壬寅` | 三會 巳午未 [natal.hour+natal.month+natal.day] (FORMED, lock=LOCKED_FULL, trans=none (三合/三會 lock is LOCKED_FULL, not TRANSFORMED; 0.1c U6)) | 五合 丁壬 (ESCALATED, gate=ESCALATED); 五合 甲己 (COMBINED, gate=ESCALATED) | 害 寅巳 (ESCALATED: ['as counted', 'NOT_FIRING']); 破 戌未 (ESCALATED: ['as counted', 'NOT_FIRING']) | E-21@五合 丁壬; E-23-scope@害 寅巳; E-23-scope@破 戌未; gate@五合 丁壬; gate@五合 甲己 | no |
| `T13` | 驚蟄 | `2027-03-05T19:39` | `2027-04-05T00:17` | `prospective` | `壬寅 / 丁未 / 癸卯` | 三會 巳午未 [natal.hour+natal.month+natal.day] (FORMED, lock=LOCKED_FULL, trans=none (三合/三會 lock is LOCKED_FULL, not TRANSFORMED; 0.1c U6)); 六合 卯戌 [monthly+natal.year] (FORMED, lock=LOCKED_FULL, trans=ESCALATED) | 五合 丁壬 (ESCALATED, gate=ESCALATED); 五合 甲己 (COMBINED, gate=ESCALATED) | 害 寅巳 (ELIMINATED); 破 午卯 (ELIMINATED); 破 戌未 (ESCALATED: ['as counted', 'NOT_FIRING']) | E-21@五合 丁壬; E-23-scope@破 戌未; E-5@六合 卯戌 [monthly+natal.year]; gate@五合 丁壬; gate@五合 甲己 | no |
| `T14` | 清明 | `2027-04-05T00:17` | `2027-05-05T17:25` | `prospective` | `壬寅 / 丁未 / 甲辰` | 三會 巳午未 [natal.hour+natal.month+natal.day] (FORMED, lock=LOCKED_FULL, trans=none (三合/三會 lock is LOCKED_FULL, not TRANSFORMED; 0.1c U6)) | 五合 丁壬 (ESCALATED, gate=NOT_MET); 五合 甲己 (ESCALATED, gate=UNDETERMINED (有戊字間之 not evaluable: no single natal combining pair)) | 沖 辰戌 (FULL_FORCE); 害 寅巳 (ELIMINATED); 破 戌未 (ESCALATED: ['as counted', 'NOT_FIRING']) | E-21@五合 丁壬; E-21@五合 甲己; E-23-scope@破 戌未 | no |
| `T15` | 立夏 | `2027-05-05T17:25` | `2027-06-05T21:25` | `prospective` | `壬寅 / 丁未 / 乙巳` | 三會 巳午未 [natal.hour+natal.month+natal.day] (FORMED, lock=LOCKED_FULL, trans=none (三合/三會 lock is LOCKED_FULL, not TRANSFORMED; 0.1c U6)) | 五合 丁壬 (ESCALATED, gate=NOT_MET); 五合 甲己 (COMBINED, gate=ESCALATED) | 害 寅巳 (ESCALATED: ['as counted', 'NOT_FIRING']); 破 戌未 (ESCALATED: ['as counted', 'NOT_FIRING']) | E-21@五合 丁壬; E-23-scope@害 寅巳; E-23-scope@破 戌未; gate@五合 甲己 | no |
| `T16` | 芒種 | `2027-06-05T21:25` | `2027-07-07T07:37` | `prospective` | `壬寅 / 丁未 / 丙午` | 三合 寅午戌 [decade+monthly+natal.year] (FORMED, lock=LOCKED_FULL, trans=none (三合/三會 lock is LOCKED_FULL, not TRANSFORMED; 0.1c U6)); 三會 巳午未 [natal.hour+natal.month+natal.day] (FORMED, lock=LOCKED_FULL, trans=none (三合/三會 lock is LOCKED_FULL, not TRANSFORMED; 0.1c U6)) | 五合 丁壬 (ESCALATED, gate=NOT_MET); 五合 甲己 (COMBINED, gate=MET) | 害 寅巳 (ELIMINATED); 破 戌未 (ESCALATED: ['as counted', 'NOT_FIRING']); 自刑 午午 (ELIMINATED) | E-21@五合 丁壬; E-23-scope@破 戌未 | no |
| `T17` | 小暑 | `2027-07-07T07:37` | `2027-08-07T17:26` | `prospective` | `壬寅 / 丁未 / 丁未` | 三會 巳午未 [natal.hour+natal.month+natal.day] (FORMED, lock=LOCKED_FULL, trans=none (三合/三會 lock is LOCKED_FULL, not TRANSFORMED; 0.1c U6)) | 五合 丁壬 (ESCALATED, gate=ESCALATED); 五合 甲己 (COMBINED, gate=MET) | 害 寅巳 (ELIMINATED); 破 戌未 (ESCALATED: ['as counted', 'NOT_FIRING']) | E-21@五合 丁壬; E-23-scope@破 戌未; gate@五合 丁壬 | no |
| `T18` | 立秋 | `2027-08-07T17:26` | `2027-09-07T20:28` | `prospective` | `壬寅 / 丁未 / 戊申` | 三會 巳午未 [natal.hour+natal.month+natal.day] (FORMED, lock=LOCKED_FULL, trans=none (三合/三會 lock is LOCKED_FULL, not TRANSFORMED; 0.1c U6)) | 五合 丁壬 (ESCALATED, gate=NOT_MET); 五合 甲己 (COMBINED, gate=ESCALATED) | 沖 寅申 (FULL_FORCE); 害 寅巳 (ELIMINATED); 破 戌未 (ESCALATED: ['as counted', 'NOT_FIRING']); 破 申巳 (ELIMINATED); 刑 寅巳申 (ELIMINATED) | E-21@五合 丁壬; E-23-scope@破 戌未; gate@五合 甲己 | no |
| `T19` | 白露 | `2027-09-07T20:28` | `2027-10-08T12:17` | `prospective` | `壬寅 / 丁未 / 己酉` | 三會 巳午未 [natal.hour+natal.month+natal.day] (FORMED, lock=LOCKED_FULL, trans=none (三合/三會 lock is LOCKED_FULL, not TRANSFORMED; 0.1c U6)) | 五合 丁壬 (ESCALATED, gate=NOT_MET); 五合 甲己 (ESCALATED, gate=ESCALATED) | 害 寅巳 (ELIMINATED); 害 酉戌 (FULL_FORCE); 破 戌未 (ESCALATED: ['as counted', 'NOT_FIRING']) | E-21@五合 丁壬; E-21@五合 甲己; E-23-scope@破 戌未; gate@五合 甲己 | no |
| `T20` | 寒露 | `2027-10-08T12:17` | `2027-11-07T15:38` | `prospective` | `壬寅 / 丁未 / 庚戌` | 三會 巳午未 [natal.hour+natal.month+natal.day] (FORMED, lock=LOCKED_FULL, trans=none (三合/三會 lock is LOCKED_FULL, not TRANSFORMED; 0.1c U6)) | 五合 丁壬 (ESCALATED, gate=NOT_MET); 五合 甲己 (COMBINED, gate=MET) | 害 寅巳 (ELIMINATED); 破 戌未 (ESCALATED: ['as counted', 'NOT_FIRING']) | E-21@五合 丁壬; E-23-scope@破 戌未 | no |
| `T21` | 立冬 | `2027-11-07T15:38` | `2027-12-07T08:37` | `prospective` | `壬寅 / 丁未 / 辛亥` | 三會 巳午未 [natal.hour+natal.month+natal.day] (FORMED, lock=LOCKED_FULL, trans=none (三合/三會 lock is LOCKED_FULL, not TRANSFORMED; 0.1c U6)); 六合 寅亥 [decade+monthly] (FORMED, lock=LOCKED_FULL, trans=ESCALATED) | 五合 丁壬 (ESCALATED, gate=ESCALATED); 五合 丙辛 (ESCALATED, gate=ESCALATED); 五合 甲己 (COMBINED, gate=ESCALATED) | 沖 巳亥 (ELIMINATED); 害 寅巳 (ELIMINATED); 破 寅亥 (ESCALATED: ['ELIMINATED', 'FULL_FORCE']); 破 戌未 (ESCALATED: ['as counted', 'NOT_FIRING']) | E-21@五合 丁壬; E-21@五合 丙辛; E-23-scope@破 戌未; E-38@六合 寅亥 [decade+monthly]; E-5@六合 寅亥 [decade+monthly]; U5@六合 寅亥 [decade+monthly]@monthly; gate@五合 丁壬; gate@五合 丙辛; gate@五合 甲己 | no |
| `T22` | 大雪 | `2027-12-07T08:37` | `2028-01-05T19:54` | `prospective` | `壬寅 / 丁未 / 壬子` | 三會 巳午未 [natal.hour+natal.month+natal.day] (FORMED, lock=LOCKED_FULL, trans=none (三合/三會 lock is LOCKED_FULL, not TRANSFORMED; 0.1c U6)) | 五合 丁壬 (ESCALATED, gate=NOT_MET); 五合 甲己 (COMBINED, gate=ESCALATED) | 沖 子午 (ELIMINATED); 害 子未 (ESCALATED: ['as counted', 'NOT_FIRING']); 害 寅巳 (ELIMINATED); 破 戌未 (ESCALATED: ['as counted', 'NOT_FIRING']) | E-21@五合 丁壬; E-23-scope@害 子未; E-23-scope@破 戌未; gate@五合 甲己 | no |
| `T23` | 小寒 | `2028-01-05T19:54` | `2028-02-04T07:31` | `prospective` | `壬寅 / 丁未 / 癸丑` | 三會 巳午未 [natal.hour+natal.month+natal.day] (FORMED, lock=LOCKED_FULL, trans=none (三合/三會 lock is LOCKED_FULL, not TRANSFORMED; 0.1c U6)) | 五合 丁壬 (ESCALATED, gate=NOT_MET); 五合 甲己 (COMBINED, gate=MET) | 沖 丑未 (FULL_FORCE); 害 丑午 (ELIMINATED); 害 寅巳 (ELIMINATED); 破 戌未 (ESCALATED: ['as counted', 'NOT_FIRING']); 刑 丑戌未 (ESCALATED: ['as counted', 'NOT_FIRING']) | E-21@五合 丁壬; E-23-scope@刑 丑戌未; E-23-scope@破 戌未 | no |
| `T24` | 立春 | `2028-02-04T07:31` | `2028-03-05T01:24` | `prospective` | `壬寅 / 戊申 / 甲寅` | 三會 巳午未 [natal.hour+natal.month+natal.day] (FORMED, lock=LOCKED_FULL, trans=none (三合/三會 lock is LOCKED_FULL, not TRANSFORMED; 0.1c U6)) | 五合 甲己 (ESCALATED, gate=ESCALATED) | 沖 寅申 (ESCALATED: ['NOT_FIRING', 'FULL_FORCE']); 害 寅巳 (ESCALATED: ['as counted', 'NOT_FIRING']); 破 戌未 (ELIMINATED); 破 申巳 (ELIMINATED); 刑 寅巳申 (ESCALATED: ['as counted', 'NOT_FIRING']) | E-21@五合 甲己; E-23-scope@刑 寅巳申; E-23-scope@害 寅巳; E-23-scope@沖 寅申; gate@五合 甲己 | no |
| `T25` | 驚蟄 | `2028-03-05T01:24` | `2028-04-04T06:03` | `prospective` | `壬寅 / 戊申 / 乙卯` | 三會 巳午未 [natal.hour+natal.month+natal.day] (FORMED, lock=LOCKED_FULL, trans=none (三合/三會 lock is LOCKED_FULL, not TRANSFORMED; 0.1c U6)); 六合 卯戌 [monthly+natal.year] (FORMED, lock=LOCKED_FULL, trans=ESCALATED) | 五合 甲己 (COMBINED, gate=ESCALATED) | 沖 寅申 (FULL_FORCE); 害 寅巳 (ELIMINATED); 破 午卯 (ELIMINATED); 破 戌未 (ELIMINATED); 破 申巳 (ELIMINATED); 刑 寅巳申 (ELIMINATED) | E-5@六合 卯戌 [monthly+natal.year]; gate@五合 甲己 | no |
| `T26` | 清明 | `2028-04-04T06:03` | `2028-05-04T23:12` | `prospective` | `壬寅 / 戊申 / 丙辰` | 三會 巳午未 [natal.hour+natal.month+natal.day] (FORMED, lock=LOCKED_FULL, trans=none (三合/三會 lock is LOCKED_FULL, not TRANSFORMED; 0.1c U6)) | 五合 甲己 (COMBINED, gate=MET) | 沖 寅申 (FULL_FORCE); 沖 辰戌 (FULL_FORCE); 害 寅巳 (ELIMINATED); 破 戌未 (ELIMINATED); 破 申巳 (ELIMINATED); 刑 寅巳申 (ELIMINATED) | — | no |
| `T27` | 立夏 | `2028-05-04T23:12` | `2028-06-05T03:16` | `prospective` | `壬寅 / 戊申 / 丁巳` | 三會 巳午未 [natal.hour+natal.month+natal.day] (FORMED, lock=LOCKED_FULL, trans=none (三合/三會 lock is LOCKED_FULL, not TRANSFORMED; 0.1c U6)); 六合 巳申 [monthly+annual] (FORMED, lock=LOCKED_FULL, trans=NEUTRALIZED) | 五合 丁壬 (ESCALATED, gate=NOT_MET); 五合 甲己 (COMBINED, gate=ESCALATED) | 沖 寅申 (ELIMINATED); 害 寅巳 (ESCALATED: ['as counted', 'NOT_FIRING']); 破 戌未 (ELIMINATED); 破 申巳 (ESCALATED: ['as counted', 'NOT_FIRING']); 刑 寅巳申 (ESCALATED: ['as counted', 'NOT_FIRING']) | E-21@五合 丁壬; E-23-scope@刑 寅巳申; E-23-scope@害 寅巳; E-23-scope@破 申巳; gate@五合 甲己 | no |
| `T28` | 芒種 | `2028-06-05T03:16` | `2028-07-06T13:30` | `prospective` | `壬寅 / 戊申 / 戊午` | 三合 寅午戌 [decade+monthly+natal.year] (FORMED, lock=LOCKED_FULL, trans=none (三合/三會 lock is LOCKED_FULL, not TRANSFORMED; 0.1c U6)); 三會 巳午未 [natal.hour+natal.month+natal.day] (FORMED, lock=LOCKED_FULL, trans=none (三合/三會 lock is LOCKED_FULL, not TRANSFORMED; 0.1c U6)) | 五合 甲己 (COMBINED, gate=MET) | 沖 寅申 (ELIMINATED); 害 寅巳 (ELIMINATED); 破 戌未 (ELIMINATED); 破 申巳 (ELIMINATED); 刑 寅巳申 (ELIMINATED); 自刑 午午 (ELIMINATED) | — | no |
| `T29` | 小暑 | `2028-07-06T13:30` | `2028-08-06T23:21` | `prospective` | `壬寅 / 戊申 / 己未` | 三會 巳午未 [natal.hour+natal.month+natal.day] (FORMED, lock=LOCKED_FULL, trans=none (三合/三會 lock is LOCKED_FULL, not TRANSFORMED; 0.1c U6)) | 五合 甲己 (ESCALATED, gate=UNDETERMINED (有戊字間之 not evaluable: no single natal combining pair)) | 沖 寅申 (FULL_FORCE); 害 寅巳 (ELIMINATED); 破 戌未 (ESCALATED: ['as counted', 'NOT_FIRING']); 破 申巳 (ELIMINATED); 刑 寅巳申 (ELIMINATED) | E-21@五合 甲己; E-23-scope@破 戌未 | no |
| `T30` | 立秋 | `2028-08-06T23:21` | `2028-09-07T02:22` | `prospective` | `壬寅 / 戊申 / 庚申` | 三會 巳午未 [natal.hour+natal.month+natal.day] (FORMED, lock=LOCKED_FULL, trans=none (三合/三會 lock is LOCKED_FULL, not TRANSFORMED; 0.1c U6)) | 五合 甲己 (COMBINED, gate=ESCALATED) | 沖 寅申 (ESCALATED: ['NOT_FIRING', 'FULL_FORCE']); 害 寅巳 (ELIMINATED); 破 戌未 (ELIMINATED); 破 申巳 (ESCALATED: ['as counted', 'NOT_FIRING']); 刑 寅巳申 (ESCALATED: ['as counted', 'NOT_FIRING']) | E-23-scope@刑 寅巳申; E-23-scope@沖 寅申; E-23-scope@破 申巳; gate@五合 甲己 | no |
| `T31` | 白露 | `2028-09-07T02:22` | `2028-10-07T18:08` | `prospective` | `壬寅 / 戊申 / 辛酉` | 三會 巳午未 [natal.hour+natal.month+natal.day] (FORMED, lock=LOCKED_FULL, trans=none (三合/三會 lock is LOCKED_FULL, not TRANSFORMED; 0.1c U6)); 三會 申酉戌 [annual+monthly+natal.year] (FORMED, lock=LOCKED_FULL, trans=none (三合/三會 lock is LOCKED_FULL, not TRANSFORMED; 0.1c U6)) | 五合 丙辛 (ESCALATED, gate=NOT_MET); 五合 甲己 (COMBINED, gate=ESCALATED) | 沖 寅申 (ELIMINATED); 害 寅巳 (ELIMINATED); 害 酉戌 (ESCALATED: ['ELIMINATED', 'FULL_FORCE']); 破 戌未 (ELIMINATED); 破 申巳 (ELIMINATED); 刑 寅巳申 (ELIMINATED) | E-21@五合 丙辛; E-38@三會 申酉戌 [annual+monthly+natal.year]; gate@五合 甲己 | no |
| `T32` | 寒露 | `2028-10-07T18:08` | `2028-11-06T21:27` | `prospective` | `壬寅 / 戊申 / 壬戌` | 三會 巳午未 [natal.hour+natal.month+natal.day] (FORMED, lock=LOCKED_FULL, trans=none (三合/三會 lock is LOCKED_FULL, not TRANSFORMED; 0.1c U6)) | 五合 甲己 (COMBINED, gate=MET) | 沖 寅申 (FULL_FORCE); 害 寅巳 (ELIMINATED); 破 戌未 (ESCALATED: ['as counted', 'NOT_FIRING']); 破 申巳 (ELIMINATED); 刑 寅巳申 (ELIMINATED) | E-23-scope@破 戌未 | no |
| `T33` | 立冬 | `2028-11-06T21:27` | `2028-12-06T14:24` | `prospective` | `壬寅 / 戊申 / 癸亥` | 三會 巳午未 [natal.hour+natal.month+natal.day] (FORMED, lock=LOCKED_FULL, trans=none (三合/三會 lock is LOCKED_FULL, not TRANSFORMED; 0.1c U6)); 六合 寅亥 [decade+monthly] (FORMED, lock=LOCKED_FULL, trans=ESCALATED) | 五合 戊癸 (ESCALATED, gate=ESCALATED); 五合 甲己 (COMBINED, gate=ESCALATED) | 沖 寅申 (ELIMINATED); 沖 巳亥 (ELIMINATED); 害 寅巳 (ELIMINATED); 害 申亥 (ELIMINATED); 破 寅亥 (ESCALATED: ['ELIMINATED', 'FULL_FORCE']); 破 戌未 (ELIMINATED); 破 申巳 (ELIMINATED); 刑 寅巳申 (ELIMINATED) | E-21@五合 戊癸; E-38@六合 寅亥 [decade+monthly]; E-5@六合 寅亥 [decade+monthly]; U5@六合 寅亥 [decade+monthly]@monthly; gate@五合 戊癸; gate@五合 甲己 | no |
| `T34` | 大雪 | `2028-12-06T14:24` | `2029-01-05T01:41` | `prospective` | `壬寅 / 戊申 / 甲子` | 三會 巳午未 [natal.hour+natal.month+natal.day] (FORMED, lock=LOCKED_FULL, trans=none (三合/三會 lock is LOCKED_FULL, not TRANSFORMED; 0.1c U6)) | 五合 甲己 (ESCALATED, gate=ESCALATED) | 沖 子午 (ELIMINATED); 沖 寅申 (FULL_FORCE); 害 子未 (ELIMINATED); 害 寅巳 (ELIMINATED); 破 戌未 (ELIMINATED); 破 申巳 (ELIMINATED); 刑 寅巳申 (ELIMINATED) | E-21@五合 甲己; gate@五合 甲己 | no |
| `T35` | 小寒 | `2029-01-05T01:41` | `2029-02-03T13:20` | `prospective` | `壬寅 / 戊申 / 乙丑` | 三會 巳午未 [natal.hour+natal.month+natal.day] (FORMED, lock=LOCKED_FULL, trans=none (三合/三會 lock is LOCKED_FULL, not TRANSFORMED; 0.1c U6)) | 五合 甲己 (COMBINED, gate=MET) | 沖 丑未 (ELIMINATED); 沖 寅申 (FULL_FORCE); 害 丑午 (ELIMINATED); 害 寅巳 (ELIMINATED); 破 戌未 (ELIMINATED); 破 申巳 (ELIMINATED); 刑 丑戌未 (ELIMINATED); 刑 寅巳申 (ELIMINATED) | — | no |

---

## Layer 10 — Decoy Cohort, Blinding Note & Prospective Scorecard Template

- **Matched decoy batch size:** `6` charts (1 target + `5` matched decoys; custodian key kept outside any masked LLM prompt).
- **Masking caveat:** Raw sexagenary pillars still leak the 60-year cycle and famous charts can be recognized by LLMs; decoy batching is leakage reduction (`decoy_masked_retrospective`), NOT true amnesia.

### Decoy Batch Preview (identity-stripped)

| Code | Hour? | Natal Pillars | DM / Month | Formation | Escalations |
|---|---|---|---|---|---|
| `C01` | yes | `丙申 · 甲午 · 己酉 · 己巳` | `己 / 午` | `PROPOSED` | E-38@六合 巳申 [natal.hour+natal.year] |
| `C02` | yes | `丙戌 · 甲午 · 己未 · 己巳` | `己 / 午` | `ESCALATED` | — |
| `C03` | yes | `辛卯 · 甲午 · 己丑 · 辛未` | `己 / 午` | `PROPOSED` | U5@六合 午未 [natal.month+natal.hour]@natal; U8@六合 午未 [natal.month+natal.hour]:natal.hour×natal.day |
| `C04` | yes | `丙午 · 甲午 · 己酉 · 壬申` | `己 / 午` | `PROPOSED` | — |
| `C05` | yes | `壬午 · 丙午 · 己亥 · 戊辰` | `己 / 午` | `PROPOSED` | — |
| `C06` | yes | `丙辰 · 甲午 · 己亥 · 戊辰` | `己 / 午` | `PROPOSED` | — |

### Prospective Window Scorecard Template (fill only after external timestamp & window close)

| Relative ID | Window Class | Pre-Registered Structural Hypothesis | Documented Institutional Context | Observed Public Action (if any) | Score (`hit`/`null`/`contrary`/`indeterminate`) |
|---|---|---|---|---|---|
| `T12`–`T23` (`丁未` year) | `prospective` | *(freeze before `立春` 2027)* | *(keep separate)* | *(record post-window)* | *(pending)* |
| `T24`–`T35` (`戊申` year) | `prospective` | *(freeze before `立春` 2028)* | *(keep separate)* | *(record post-window)* | *(pending)* |

---

## Retrospective Limit & Pre-Registered 2027–2028 Terrain Note

### Why Cuba / Why Now (December 28, 2026) — What This Chart Cannot Explain

- **Hard limit (stated plainly):** This chart **cannot explain why Cuba, why December 28, 2026, or the decision to strike**. Military actions are caused by human decisions, national-security strategy, intelligence assessments, alliances, and political pressure — never by a birth chart.
- **Engine record at `T10` (`大雪`, *Major Snow*, `庚子`, Yang Metal / Rat, `2026-12-07` → `2027-01-05`):** Even though Rat / Water (`子`) appears on the month pillar, both `沖 子午` (*Rat–Horse clash*) and `害 子未` (*Rat–Goat harm*) are **`ELIMINATED`** by 2026's two locked Fire frames (`三合 寅午戌`, *Tiger–Horse–Dog three-branch Fire combination*, and `三會 巳午未`, *Snake–Horse–Goat directional Fire meeting*).
- **No post-hoc rationalization:** Treating eliminated clash tokens as proof of calm — or inventing a retroactive story that "predicts" December 28 after seeing the headline — would be **post-hoc rationalization** (retrospective fitting). What 2026's terrain actually shows is **sustained, enclosed Fire–Earth concentration with zero natal Water across all 12 solar-node (`節`) intervals (`T00`–`T11`)**.

### Where the Terrain Moves in 2027 & 2028 — Pre-Registered Prospective Hypotheses

*Frozen before `立春` (*Start of Spring*) 2027 (`2027-02-04 01:46 UTC`). These are structural terrain windows to test openly — **not** predictions of wars, court rulings, elections, health, or market events.*

- **January 2027 transition (`T10` → `T11`, `小寒`, *Minor Cold*, `辛丑`, Yin Metal / Ox, `2027-01-05` → `2027-02-04`):** Final month of 2026's double Fire lock. Yin Metal (`辛`, the engine's `F4` discharge stem) surfaces openly (`丙辛`, Yang Fire–Yin Metal pairing `ESCALATED`, `gate=NOT_MET`) alongside `害 丑午` (*Ox–Horse harm*, `ESCALATED`).
- **2027 — `丁未` (Yin Fire / Goat, `T12`–`T23`, starting `2027-02-04 01:46 UTC`):**
  - `三合 寅午戌` (*Tiger–Horse–Dog Fire combination*) releases everywhere except `T16` (`芒種`, *Grain in Ear*, June `丙午` Yang Fire / Horse month), while `三會 巳午未` (*Snake–Horse–Goat Fire meeting*) stays `LOCKED_FULL` (hour-dependent).
  - **`丁壬合`** (*Yin Fire–Yang Water pairing*) ties/contests the decade's rare Yang Water (`壬` in `壬寅`, Yang Water / Tiger, 2024–2034) all year (`E-21`: never a certified Wood transformation).
  - Repeated Goat / dry Earth (`未`) favors hardening over easy compromise and reopens **`破 戌未`** (*Dog–Goat destruction*) as a non-firing scope escalation (`['as counted', 'NOT_FIRING']`) all year.
  - **Key 2027 structural windows to watch (not event forecasts):**
    - `T13` (`驚蟄`, *Awakening of Insects*, `癸卯`, Yin Water / Rabbit, Mar 5 – Apr 5): tested Water window; `六合 卯戌` (*Rabbit–Dog combination*) locks with unresolved transformation.
    - `T14` (`清明`, *Clear Brightness*, `甲辰`, Yang Wood / Dragon, Apr 5 – May 5): **`沖 辰戌`** (*Dragon–Dog clash*, `FULL_FORCE`) + `甲己` (*Yang Wood–Yin Earth pairing*) escalated.
    - `T17` (`小暑`, *Minor Heat*, `丁未`, Yin Fire / Goat, Jul 7 – Aug 7): **`歲月並臨`** (*year and month pillars coincide*) — peak repetition and binding on `丁壬`.
    - `T18` (`立秋`, *Beginning of Autumn*, `戊申`, Yang Earth / Monkey, Aug 7 – Sep 7): **`沖 寅申`** (*Tiger–Monkey clash*, `FULL_FORCE`) against decade Tiger (`寅`).
    - `T19` (`白露`, *White Dew*, `己酉`, Yin Earth / Rooster, Sep 7 – Oct 8): **`害 酉戌`** (*Rooster–Dog harm*, `FULL_FORCE`).
    - `T21` (`立冬`, *Beginning of Winter*, `辛亥`, Yin Metal / Pig, Nov 7 – Dec 7): densest escalation knot (9 unresolved rule/scope flags; Metal & Water appear under heavy binding).
    - `T23` (`小寒`, *Minor Cold*, `癸丑`, Yin Water / Ox, Jan 5 – Feb 4, 2028): Water alongside **`沖 丑未`** (*Ox–Goat clash*, `FULL_FORCE`); three-branch punishment `刑 丑戌未` (*Ox–Dog–Goat punishment*) remains `NOT_FIRING`.
- **2028 — `戊申` (Yang Earth / Monkey, `T24`–`T35`, starting `2028-02-04 07:31 UTC`):**
  - **Split year (cannot be averaged):** `沖 寅申` (*Tiger–Monkey clash* against decade Tiger `寅`) is **`FULL_FORCE`** in 6 months (`T25`, **`T26 清明 丙辰`** *Clear Brightness, Yang Fire / Dragon* double clash `沖 寅申` + `沖 辰戌`, `T29`, `T32`, `T34`, `T35`), **`ELIMINATED`** in 4 months (`T27` May, `T28` June — renewed double Fire lock, `T31` Sep, `T33` Nov), and **`ESCALATED`** in 2 bookend months (`T24` Feb, `T30` Aug).
- **Scoring discipline:** Score every interval — including quiet/null windows, misses, and non-events — only after each window closes, keeping documented historical/institutional context in a separate column from structural resonance.
