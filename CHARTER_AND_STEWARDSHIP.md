# Charter and Stewardship — PillarMind Private Study

> A plain-text, self-contained archive modeled on the durability of Da Vinci's notebooks: readable without proprietary software, sealed against hindsight rewriting, and strictly separated between private research and anything shared in public.

---

## 1. Purpose and Ethos

This archive exists for disciplined classical Four-Classic BaZi (*子平八字*) inquiry across:

- *《子平真詮》* (Shen Xiaozhan — Month-Command structure, *順用* / *逆用*, *相神*)
- *《窮通寶鑑》* (seasonal climate conditioning, *調候*)
- *《滴天髓》* (Qi momentum, rooting, flow, and bridging)
- *《神峰通考》* (structural disease-and-medicine, *病藥說*)

**Core principles:**

- **Blind-eye reading:** Read natural climate, structure, rooting, and timing symmetrically for every chart — stripped of superstition, luck-selling, fatalism, class bias, and moral verdicts.
- **No false certainty:** Preserve every missing birth hour, unverified transcription, competing classical reading, and open resolver escalation (`E-21`, `E-18-scope`, `E-23-scope`, `N25`, `N50`, `E-19`, `Patch 3`).
- **Free will and ordinary causes:** A chart names seasonal terrain, not destiny. Public outcomes always retain full weight for ordinary historical, institutional, and personal decisions.

---

## 2. Keep-All-Research Rule

Nothing discovered during research is discarded simply because it is unfinished, ambiguous, or omitted from a book chapter:

- Every blind read, deep-read worksheet, audit report, source witness, competing hypothesis, and post-outcome comparison stays permanently inside the study archive.
- **Publication is a separate promotion gate.** When preparing a book chapter or public case study, an editor selects *only* the elements that pass ethical, privacy, verification, and editorial rules — leaving the full research intact behind the seal.
- **Sealed artifacts are immutable.** Corrections, later verifications, and new primary sources are always added as new dated appendices or post-outcome packages — never by overwriting a sealed pre-outcome file.

---

## 3. Two-Vault Privacy Boundary

Never mix living private individuals' birth data into a cloud-synced research repository:

| Vault | Allowed contents | Storage rule |
|---|---|---|
| **`pillarmind-study`** *(Private Research Vault)* | Classical texts & scan manifests, verification code, Kimi audits, hash-only ledger (`ledger/sealed_hashes.csv`), and **public-figure research / book drafts only**. | Safe for a **private GitHub repo** + offline encrypted `git bundle` mirror. |
| **Offline Private-People Vault** *(never in Git)* | Your own birth chart, living private individuals who explicitly requested a reading, consent notes, and any identity-to-`study_id` mapping. | Stored strictly offline inside an encrypted local volume (e.g., BitLocker, VeraCrypt, or `age`-encrypted archive). Never push to GitHub or any cloud Git host. |

**May never be made public without explicit consent / review:**

- Private individuals' names, birth dates, locations, charts, or readings.
- Unverified secondary transcriptions presented as scan-verified classical quotations.
- Health, mortality, financial, legal, scandal, or moral verdicts about any person.
- Raw AI reasoning logs or unredacted sealed folders.

---

## 4. Cryptographic Seal and Longevity Verification

Every study uses plain **UTF-8 Markdown**, **canonical JSON**, and **SHA-256** checksums so any steward decades from now can read and verify the archive with standard tools — no database, SaaS subscription, or proprietary app required.

### Verify a sealed study folder

```powershell
python -c "import pathlib, sys; sys.path.insert(0, 'experiments'); import seal_study; print(seal_study.verify_seal(pathlib.Path('studies/sealed/<study_id>')))"
```

Expected output: `(True, [])`.

You can also verify any file directly with `sha256sum` or `Get-FileHash -Algorithm SHA256`.

### Anchor the hash-only ledger outside your local clock

`pre_outcome_seal.sha256` proves bytes have not changed relative to the saved hash, using a self-attested local UTC clock. To prove **when** a hash existed without exposing a single word of the study:

1. Export the non-identifying hash row (already includes a 256-bit random commitment nonce inside the manifest):
   ```powershell
   python -c "import pathlib, sys; sys.path.insert(0, 'experiments'); import seal_study; print(seal_study.append_hash_ledger(pathlib.Path('studies/sealed/<study_id>'), pathlib.Path('ledger/sealed_hashes.csv')))"
   ```
2. Optionally anchor `ledger/sealed_hashes.csv` with [OpenTimestamps](https://opentimestamps.org/) (`ots stamp ledger/sealed_hashes.csv`) to produce a free, offline-verifiable `.ots` proof file anchored to the Bitcoin blockchain — or mirror **only** `ledger/sealed_hashes.csv` to a separate public hash-only repo.

---

## 5. 3-2-1 Backup and Succession Checklist

So the work outlives any single laptop, account, or person:

1. **Private cloud copy:** Create a **private** GitHub repository for `pillarmind-study` (after verifying `git ls-files` contains zero private files, `_private_*`, `studies/sealed/`, or `.env`).
2. **GitHub Account Successor:** In GitHub Settings → Account → *Legacy contact / Successor*, designate a trusted person who can take stewardship of the repository.
3. **Offline media copy (`git bundle`):** Periodically run:
   ```powershell
   git bundle create pillarmind-study-YYYY-MM-DD.bundle --all
   ```
   Store that single-file full Git history on an **encrypted USB drive or SSD** stored separately from your computer (plus a separate encrypted copy of the offline private-people vault if you wish to bequeath it).
4. **Plain-text custodian note:** Keep a printed sheet alongside the backup drive explaining the two-vault boundary, where decryption keys live, and how to read this file first.
