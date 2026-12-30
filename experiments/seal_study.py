"""Two-stage SHA-256 sealing protocol for PillarMind Private Study.

Important epistemic limits:
  - A SHA-256 hash proves bytes have not changed relative to a retained hash.
  - A local UTC timestamp is self-attested unless anchored to an external log.
  - A seal does NOT erase prior biographical knowledge; label identity-known
    studies honestly as `sealed_identity_known_retrospective`.
  - Hashing is NOT encryption: keep private study folders local and gitignored.
"""
from __future__ import annotations

import csv
import datetime as dt
import hashlib
import json
import os
import pathlib
import secrets
import tempfile

SEAL_SCHEMA = "pillarmind.study-seal/v1"
LEDGER_FIELDS = (
    "study_id",
    "created_at_utc",
    "blindness_mode",
    "outcome_cutoff",
    "pre_outcome_seal_sha256",
    "post_outcome_seal_sha256",
)


def canonical_json_bytes(obj: object) -> bytes:
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: pathlib.Path) -> str:
    return sha256_bytes(path.read_bytes())


def create_blind_seal(
    parent_dir: pathlib.Path,
    *,
    preregistration: dict,
    analysis_input: dict,
    prompt_text: str,
    blind_read_md: str,
    provenance: dict,
    blindness_mode: str = "sealed_identity_known_retrospective",
    outcome_cutoff: str = "",
    study_id: str | None = None,
) -> dict:
    """Create a brand-new immutable sealed pre-outcome study folder (never overwrites)."""
    sid = study_id or f"study-{secrets.token_hex(8)}"
    study_dir = parent_dir / sid
    if study_dir.exists():
        raise FileExistsError(f"Refusing to overwrite existing sealed study directory: {study_dir}")
    study_dir.mkdir(parents=True, exist_ok=False)

    nonce = secrets.token_hex(32)  # 256-bit commitment nonce
    created_at = dt.datetime.now(dt.timezone.utc).isoformat()

    artifacts = {
        "preregistration.json": canonical_json_bytes(preregistration),
        "analysis_input.json": canonical_json_bytes(analysis_input),
        "prompt.txt": prompt_text.encode("utf-8"),
        "blind_read.md": blind_read_md.encode("utf-8"),
    }
    file_records = {}
    for name, data in artifacts.items():
        (study_dir / name).write_bytes(data)
        file_records[name] = {"bytes": len(data), "sha256": sha256_bytes(data)}

    manifest = {
        "schema": SEAL_SCHEMA,
        "study_id": sid,
        "created_at_utc": created_at,
        "timestamp_note": "self-attested local UTC clock",
        "blindness_mode": blindness_mode,
        "outcome_cutoff": outcome_cutoff,
        "commitment_nonce": nonce,
        "provenance": provenance,
        "files": file_records,
        "pre_outcome_blind_read_sha256": file_records["blind_read.md"]["sha256"],
    }
    manifest_bytes = canonical_json_bytes(manifest)
    (study_dir / "blind_manifest.json").write_bytes(manifest_bytes)
    seal_hash = sha256_bytes(manifest_bytes)
    (study_dir / "pre_outcome_seal.sha256").write_text(seal_hash + "\n", encoding="utf-8")

    return {"study_id": sid, "study_dir": str(study_dir), "pre_outcome_seal_sha256": seal_hash}


def verify_seal(study_dir: pathlib.Path) -> tuple[bool, list[str]]:
    """Verify every sealed pre-outcome file hash and the manifest seal hash."""
    errors: list[str] = []
    manifest_path = study_dir / "blind_manifest.json"
    seal_path = study_dir / "pre_outcome_seal.sha256"
    if not manifest_path.is_file() or not seal_path.is_file():
        return False, ["missing blind_manifest.json or pre_outcome_seal.sha256"]

    manifest_bytes = manifest_path.read_bytes()
    actual_seal = sha256_bytes(manifest_bytes)
    recorded_seal = seal_path.read_text(encoding="utf-8").strip()
    if actual_seal != recorded_seal:
        errors.append(f"seal mismatch: expected {recorded_seal}, got {actual_seal}")

    manifest = json.loads(manifest_bytes.decode("utf-8"))
    for name, rec in (manifest.get("files") or {}).items():
        fp = study_dir / name
        if not fp.is_file():
            errors.append(f"missing sealed file: {name}")
            continue
        actual_hash = sha256_file(fp)
        if actual_hash != rec["sha256"]:
            errors.append(f"hash mismatch for {name}: expected {rec['sha256']}, got {actual_hash}")
    return (not errors), errors


def create_post_outcome_seal(
    study_dir: pathlib.Path,
    *,
    public_record: dict,
    comparison_md: str,
) -> dict:
    """Create a separate post-outcome comparison seal linked to the pre-outcome seal."""
    ok, errs = verify_seal(study_dir)
    if not ok:
        raise ValueError(f"Cannot attach post-outcome seal; pre-outcome seal failed: {errs}")

    post_dir = study_dir / "post_outcome"
    if post_dir.exists():
        raise FileExistsError(f"Refusing to overwrite existing post_outcome directory: {post_dir}")
    post_dir.mkdir(parents=False, exist_ok=False)

    pre_seal = (study_dir / "pre_outcome_seal.sha256").read_text(encoding="utf-8").strip()
    artifacts = {
        "public_record.json": canonical_json_bytes(public_record),
        "post_outcome_comparison.md": comparison_md.encode("utf-8"),
    }
    file_records = {}
    for name, data in artifacts.items():
        (post_dir / name).write_bytes(data)
        file_records[name] = {"bytes": len(data), "sha256": sha256_bytes(data)}

    manifest = {
        "schema": SEAL_SCHEMA + "/post",
        "created_at_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "pre_outcome_seal_sha256": pre_seal,
        "public_record_sha256": file_records["public_record.json"]["sha256"],
        "post_outcome_comparison_sha256": file_records["post_outcome_comparison.md"]["sha256"],
        "files": file_records,
    }
    manifest_bytes = canonical_json_bytes(manifest)
    (post_dir / "post_outcome_manifest.json").write_bytes(manifest_bytes)
    post_seal = sha256_bytes(manifest_bytes)
    (post_dir / "post_outcome_seal.sha256").write_text(post_seal + "\n", encoding="utf-8")

    return {
        "post_dir": str(post_dir),
        "pre_outcome_seal_sha256": pre_seal,
        "post_outcome_seal_sha256": post_seal,
    }


def verify_post_outcome_seal(study_dir: pathlib.Path) -> tuple[bool, list[str]]:
    """Verify the post-outcome manifest, seal hash, link to pre-outcome seal, and artifacts."""
    errors: list[str] = []
    post_dir = study_dir / "post_outcome"
    manifest_path = post_dir / "post_outcome_manifest.json"
    seal_path = post_dir / "post_outcome_seal.sha256"
    pre_seal_path = study_dir / "pre_outcome_seal.sha256"
    if not manifest_path.is_file() or not seal_path.is_file():
        return False, ["missing post_outcome_manifest.json or post_outcome_seal.sha256"]

    manifest_bytes = manifest_path.read_bytes()
    actual_seal = sha256_bytes(manifest_bytes)
    recorded_seal = seal_path.read_text(encoding="utf-8").strip()
    if actual_seal != recorded_seal:
        errors.append(f"post_outcome seal mismatch: expected {recorded_seal}, got {actual_seal}")

    manifest = json.loads(manifest_bytes.decode("utf-8"))
    if pre_seal_path.is_file():
        expected_pre = pre_seal_path.read_text(encoding="utf-8").strip()
        if manifest.get("pre_outcome_seal_sha256") != expected_pre:
            errors.append(
                f"post_outcome pre_outcome_seal_sha256 mismatch: expected {expected_pre}, got {manifest.get('pre_outcome_seal_sha256')}"
            )

    for name, rec in (manifest.get("files") or {}).items():
        fp = post_dir / name
        if not fp.is_file():
            errors.append(f"missing post_outcome sealed file: {name}")
            continue
        actual_hash = sha256_file(fp)
        if actual_hash != rec["sha256"]:
            errors.append(f"post_outcome hash mismatch for {name}: expected {rec['sha256']}, got {actual_hash}")
    return (not errors), errors


def export_hash_ledger_row(study_dir: pathlib.Path) -> dict:
    """Return a non-identifying hash-only ledger row for a verified sealed study."""
    ok, errs = verify_seal(study_dir)
    if not ok:
        raise ValueError(f"Cannot export hash ledger row; seal failed: {errs}")

    manifest = json.loads((study_dir / "blind_manifest.json").read_text(encoding="utf-8"))
    pre_seal = (study_dir / "pre_outcome_seal.sha256").read_text(encoding="utf-8").strip()
    post_dir = study_dir / "post_outcome"
    post_seal = ""
    if post_dir.is_dir():
        post_ok, post_errs = verify_post_outcome_seal(study_dir)
        if not post_ok:
            raise ValueError(f"Cannot export hash ledger row; post_outcome seal failed: {post_errs}")
        post_seal = (post_dir / "post_outcome_seal.sha256").read_text(encoding="utf-8").strip()

    return {
        "study_id": manifest["study_id"],
        "created_at_utc": manifest["created_at_utc"],
        "blindness_mode": manifest["blindness_mode"],
        "outcome_cutoff": manifest.get("outcome_cutoff", ""),
        "pre_outcome_seal_sha256": pre_seal,
        "post_outcome_seal_sha256": post_seal,
    }


def append_hash_ledger(study_dir: pathlib.Path, ledger_csv: pathlib.Path) -> dict:
    """Idempotently and atomically record/update a study's hash-only row in a sorted UTF-8 CSV ledger."""
    row = export_hash_ledger_row(study_dir)
    ledger_csv.parent.mkdir(parents=True, exist_ok=True)

    rows_by_id: dict[str, dict] = {}
    if ledger_csv.is_file():
        with ledger_csv.open("r", encoding="utf-8", newline="") as fh:
            for existing in csv.DictReader(fh):
                if existing.get("study_id"):
                    rows_by_id[existing["study_id"]] = {k: existing.get(k, "") for k in LEDGER_FIELDS}
    rows_by_id[row["study_id"]] = row

    ordered = sorted(rows_by_id.values(), key=lambda r: (r["created_at_utc"], r["study_id"]))
    fd, tmp_name = tempfile.mkstemp(prefix=".ledger_", suffix=".tmp", dir=str(ledger_csv.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as fh:
            writer = csv.DictWriter(fh, fieldnames=LEDGER_FIELDS, lineterminator="\n")
            writer.writeheader()
            writer.writerows(ordered)
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp_name, ledger_csv)
    except Exception:
        if os.path.exists(tmp_name):
            os.unlink(tmp_name)
        raise
    return row
