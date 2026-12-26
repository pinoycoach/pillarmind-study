"""Offline pytest suite for PillarMind Private Study (P0/P1 foundation)."""
from __future__ import annotations

import datetime as dt
import pathlib
import sys
import types

import pytest

STUDY_ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(STUDY_ROOT))

import study_env  # noqa: E402
import classical_deep_read  # noqa: E402
import dual_slot_yinde  # noqa: E402
import seal_study  # noqa: E402
import tiaohou_table  # noqa: E402
from resolver import resolve_chart  # noqa: E402

# Synthetic fixture dates only (no private personal data).
SYNTH_4P = (dt.datetime(1980, 7, 10, 10, 0), "UTC", "male")
SYNTH_3P = (dt.datetime(1985, 5, 20), "UTC", None)


def test_tiaohou_registry_is_valid_immutable_and_has_zero_eligible_until_scanned():
    assert tiaohou_table.validate_registry() == []
    rep = tiaohou_table.coverage_report()
    assert rep["total_slots"] == 120
    assert rep["engine_eligible"] == 0
    assert rep["text_status"]["secondary_transcribed"] == 119
    assert rep["encoding_status"]["draft"] == 119
    ji_wu = tiaohou_table.lookup_tiaohou("己", "午")
    assert ji_wu.text_status == "secondary_transcribed"
    assert ji_wu.encoding_status == "draft"
    assert [s.stem for s in ji_wu.clauses[0].stems] == ["癸", "丙"]
    assert "取癸为要，次用丙火" in (ji_wu.base_passage_diplomatic or "")
    assert "须己壬兼用" in (tiaohou_table.lookup_tiaohou("辛", "午").base_passage_diplomatic or "")
    assert tiaohou_table.lookup_tiaohou("甲", "申").applicability_status == "month_specific"
    assert tiaohou_table.lookup_tiaohou("甲", "戌").applicability_status == "month_specific"
    assert tiaohou_table.lookup_tiaohou("乙", "丑").text_status == "unsourced"
    assert isinstance(tiaohou_table.TIAOHOU_120, types.MappingProxyType)
    with pytest.raises(TypeError):
        tiaohou_table.TIAOHOU_120[("甲", "子")] = tiaohou_table.lookup_tiaohou("甲", "酉")


def test_upstream_follower_fix_bundle_matches_contract():
    patch_dir = STUDY_ROOT / "experiments" / "yinde_upstream_patch"
    assert (patch_dir / "follower_fix.py").is_file()
    assert (patch_dir / "tiaohou_stem_fix.md").is_file()
    assert (patch_dir / "dual_slot_design.md").is_file()


def test_dual_slot_keeps_unverified_rows_non_operational_and_tristate():
    fm = resolve_chart(*SYNTH_4P, hour_known=True)
    out = dual_slot_yinde.evaluate_dual_slot(fm)
    assert out["tiaohou_yongshen"]["engine_eligible"] is False
    assert out["schools_diverge"] is None
    assert all("調候" not in r["school"] for r in out["remedies"])


def test_dual_slot_handles_unknown_hour_without_keyerror():
    fm = resolve_chart(*SYNTH_3P, hour_known=False)
    out = dual_slot_yinde.evaluate_dual_slot(fm)
    assert out["hour_known"] is False
    assert out["fuyi_yongshen"]["verification_status"] == "open_hour_unknown"
    assert out["schools_diverge"] is None
    assert out["remedies"] == []


def test_raw_stem_presence_separates_day_master_self():
    pillars = {"year": "乙酉", "month": "丙戌", "day": "甲子"}
    hidden = {"酉": ["辛"], "戌": ["戊", "辛", "丁"], "子": ["癸"]}
    res = dual_slot_yinde.raw_stem_presence("甲", pillars, hidden)
    assert res["day_master_self"] is True
    assert res["other_visible"] == []
    assert res["absent_outside_dm"] is True


def test_fixed_follower_gate_flags_open_tie_and_picks_actual_max():
    pillars = {"year": "丁巳", "month": "戊午", "day": "甲戌", "hour": "壬子"}
    hidden = {"巳": ["丙", "庚", "戊"], "午": ["丁", "己"], "戌": ["戊", "辛", "丁"], "子": ["癸"]}
    # Remove hidden support to isolate tally dominance check.
    no_support_hidden = {"巳": ["丙"], "午": ["丁"], "戌": ["戊"], "子": ["庚"]}
    clean_pillars = {"year": "丙巳", "month": "戊午", "day": "甲戌", "hour": "庚申"}
    tie = dual_slot_yinde.fixed_follower_gate(
        clean_pillars, no_support_hidden, "weak", {"water": 0, "fire": 3, "wood": 1, "metal": 0, "earth": 3}
    )
    assert tie["status"] == "open_tie" and set(tie["tied_elements"]) == {"fire", "earth"}
    clear = dual_slot_yinde.fixed_follower_gate(
        clean_pillars, no_support_hidden, "weak", {"water": 0, "fire": 4, "wood": 1, "metal": 0, "earth": 3}
    )
    assert clear["status"] == "candidate_follower" and clear["element"] == "fire"


def test_season_caveat_distinguishes_winter_from_summer():
    assert "cold/damp" in dual_slot_yinde._season_caveat("子")
    assert "hot/dry" in dual_slot_yinde._season_caveat("午")


def test_two_stage_seal_detects_tampering_and_refuses_overwrite(tmp_path):
    info = seal_study.create_blind_seal(
        tmp_path,
        preregistration={"question": "synthetic test"},
        analysis_input={"x": 1},
        prompt_text="prompt",
        blind_read_md="blind read content",
        provenance={"model": "test"},
        study_id="study-fixed",
    )
    sdir = pathlib.Path(info["study_dir"])
    assert seal_study.verify_seal(sdir) == (True, [])

    with pytest.raises(FileExistsError):
        seal_study.create_blind_seal(
            tmp_path,
            preregistration={},
            analysis_input={},
            prompt_text="",
            blind_read_md="",
            provenance={},
            study_id="study-fixed",
        )

    post = seal_study.create_post_outcome_seal(
        sdir,
        public_record={"events": []},
        comparison_md="comparison",
    )
    assert post["pre_outcome_seal_sha256"] == info["pre_outcome_seal_sha256"]

    # Tamper with blind_read.md -> verify_seal must fail.
    (sdir / "blind_read.md").write_text("tampered", encoding="utf-8")
    ok, errs = seal_study.verify_seal(sdir)
    assert ok is False and any("blind_read.md" in e for e in errs)


def test_classical_deep_read_payload_preserves_annual_and_strips_identity():
    payload = classical_deep_read.build_payload(*SYNTH_4P, hour_known=True)
    assert "chart_id" not in payload and "chart_id" not in payload["natal_map"]
    assert payload["active_2026_midyear_07_01"]["annual_pillar"]["stem"] == "丙"
    assert payload["active_2027_midyear_07_01"]["annual_pillar"]["stem"] == "丁"
    assert "pillars" in payload["natal_map"]
    assert "pillars" not in payload["active_2026_midyear_07_01"]  # no duplicated natal pillars
    with pytest.raises(ValueError, match="Identity leak"):
        classical_deep_read.assert_no_identity_leaks({"nested": [{"note": "born in Manila"}]}, ["Manila"])


def test_engine_provenance_records_commit_and_hashes():
    prov = study_env.engine_provenance()
    assert len(prov["engine_commit"]) == 40
    assert "resolver/resolve.py" in prov["module_sha256"]
    assert "yinde/follower.py" in prov["module_sha256"]


def test_hash_ledger_export_contains_only_non_identifying_hashes(tmp_path):
    info = seal_study.create_blind_seal(
        tmp_path,
        preregistration={"question": "synthetic ledger test"},
        analysis_input={"birth_note": "SENSITIVE_PROSE_MUST_NOT_APPEAR"},
        prompt_text="prompt",
        blind_read_md="PRIVATE_WORKSHEET_BODY",
        provenance={"model": "test"},
        study_id="study-ledger-test",
    )
    sdir = pathlib.Path(info["study_dir"])
    ledger = tmp_path / "ledger" / "sealed_hashes.csv"

    row1 = seal_study.append_hash_ledger(sdir, ledger)
    assert tuple(row1.keys()) == seal_study.LEDGER_FIELDS
    assert row1["pre_outcome_seal_sha256"] == info["pre_outcome_seal_sha256"]
    assert row1["post_outcome_seal_sha256"] == ""

    post = seal_study.create_post_outcome_seal(
        sdir,
        public_record={"events": []},
        comparison_md="comparison",
    )
    row2 = seal_study.append_hash_ledger(sdir, ledger)
    assert row2["post_outcome_seal_sha256"] == post["post_outcome_seal_sha256"]

    text = ledger.read_text(encoding="utf-8")
    assert "SENSITIVE_PROSE_MUST_NOT_APPEAR" not in text
    assert "PRIVATE_WORKSHEET_BODY" not in text
    lines = [ln for ln in text.splitlines() if ln.strip()]
    assert len(lines) == 2  # header + exactly 1 idempotent row


def test_gitignore_blocks_private_vault_and_sealed_studies():
    import subprocess

    gi = (STUDY_ROOT / ".gitignore").read_text(encoding="utf-8")
    for pattern in ("studies/sealed/", "*_private_*.json", "*_private_*.md", "vault/", "private_people/"):
        assert pattern in gi

    tracked = subprocess.check_output(
        ["git", "-C", str(STUDY_ROOT), "ls-files"],
        text=True,
        encoding="utf-8",
    ).splitlines()
    forbidden = [
        p for p in tracked
        if ("_private_" in p and p.endswith((".json", ".md")))
        or p.startswith(("studies/sealed/", "vault/", "private_people/"))
        or p.endswith(".env")
        or "/.env" in p
    ]
    assert forbidden == [], f"Forbidden private files tracked in git: {forbidden}"
