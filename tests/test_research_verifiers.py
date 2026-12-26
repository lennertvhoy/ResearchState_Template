"""Tests for ResearchState_Template verifiers (clean starter + negative-control fault injection)."""

from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parents[1]
VERIFY_CLAIMS = REPO_ROOT / "scripts" / "verify_claims.py"
CHECK_REGRESSION = REPO_ROOT / "scripts" / "check_metric_regression.py"


def _copy_repo(tmp_path: Path) -> Path:
    dest = tmp_path / "research_copy"
    shutil.copytree(
        REPO_ROOT,
        dest,
        ignore=shutil.ignore_patterns(".git", "__pycache__", ".pytest_cache", ".venv", "venv"),
    )
    return dest


def _run_verify(root: Path) -> tuple[int, dict]:
    proc = subprocess.run(
        [sys.executable, str(VERIFY_CLAIMS), "--root", str(root), "--json"],
        capture_output=True,
        text=True,
        check=False,
    )
    return proc.returncode, json.loads(proc.stdout)


def _run_diff(baseline: Path, candidate: Path) -> tuple[int, dict]:
    proc = subprocess.run(
        [
            sys.executable,
            str(CHECK_REGRESSION),
            "--baseline",
            str(baseline),
            "--candidate",
            str(candidate),
            "--json",
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    return proc.returncode, json.loads(proc.stdout)


def test_clean_starter_passes_all_verifiers():
    rc_c, res_c = _run_verify(REPO_ROOT)
    assert rc_c == 0, res_c
    assert res_c["ok"] is True
    assert res_c["summary"]["claims_checked"] == 2

    rc_d, res_d = _run_diff(
        REPO_ROOT / "artifacts" / "sample_summary.json",
        REPO_ROOT / "artifacts" / "sample_candidate.json",
    )
    assert rc_d == 0, res_d
    assert res_d["verdict"] == "OK"
    assert res_d["hidden_swap_detected"] is False


def test_tied_sample_reports_the_hidden_loss():
    artifacts = REPO_ROOT / "artifacts"
    rc, report = _run_diff(artifacts / "sample_summary.json", artifacts / "sample_tied.json")
    assert rc == 1 and report["verdict"] == "REGRESSION"
    assert report["hidden_swap_detected"] is True
    for run in ("baseline", "candidate"):
        assert (report[run]["passed"], report[run]["total"]) == (8, 10)
    assert report["missing_in_candidate"] == report["added_in_candidate"] == []
    assert report["regressed"] == ["trace-08"]
    assert report["fixed"] == ["trace-09"]


def test_fault_stale_artifact_sha256_rejected(tmp_path: Path):
    repo = _copy_repo(tmp_path)
    art = repo / "artifacts" / "sample_summary.json"
    art.write_text(art.read_text(encoding="utf-8") + " ", encoding="utf-8")

    rc, res = _run_verify(repo)
    assert rc == 1
    assert any(e["code"] == "ARTIFACT_SHA256_MISMATCH" for e in res["errors"])


def test_fault_metric_number_mismatch_beyond_tolerance_rejected(tmp_path: Path):
    repo = _copy_repo(tmp_path)
    claims_path = repo / "state" / "claims.yaml"
    doc = yaml.safe_load(claims_path.read_text(encoding="utf-8"))
    doc["claims"][0]["expected_value"] = 0.870  # actual is 0.845, tolerance is 0.001
    claims_path.write_text(yaml.safe_dump(doc, sort_keys=False), encoding="utf-8")

    rc, res = _run_verify(repo)
    assert rc == 1
    assert any(e["code"] == "METRIC_VALUE_MISMATCH" for e in res["errors"])


def test_fault_tampered_preregistration_after_lock_rejected(tmp_path: Path):
    repo = _copy_repo(tmp_path)
    prereg_path = repo / "state" / "preregistration.yaml"
    doc = yaml.safe_load(prereg_path.read_text(encoding="utf-8"))
    doc["sample_size_target"] = 100  # silently lowered after locking
    prereg_path.write_text(yaml.safe_dump(doc, sort_keys=False), encoding="utf-8")

    rc, res = _run_verify(repo)
    assert rc == 1
    codes = {e["code"] for e in res["errors"]}
    assert "PREREGISTRATION_TAMPERED" in codes
    assert "PREREGISTRATION_PAYLOAD_HASH_MISMATCH" in codes


def test_fault_unpinned_null_random_seed_rejected(tmp_path: Path):
    repo = _copy_repo(tmp_path)
    prereg_path = repo / "state" / "preregistration.yaml"
    doc = yaml.safe_load(prereg_path.read_text(encoding="utf-8"))
    doc["random_seed"] = None
    # Even if someone re-locks with null seed, unpinned seed must still be rejected
    payload = {k: v for k, v in doc.items() if k != "lock_sha256"}
    doc["lock_sha256"] = hashlib.sha256(
        json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("utf-8")
    ).hexdigest()
    raw = yaml.safe_dump(doc, sort_keys=False)
    prereg_path.write_text(raw, encoding="utf-8")
    (repo / "state" / "preregistration_lock.sha256").write_text(
        f"{hashlib.sha256(raw.encode('utf-8')).hexdigest()}  state/preregistration.yaml\n",
        encoding="utf-8",
    )

    rc, res = _run_verify(repo)
    assert rc == 1
    assert any(e["code"] == "UNPINNED_RANDOM_SEED" for e in res["errors"])


def test_fault_missing_sample_size_and_ci_rejected(tmp_path: Path):
    repo = _copy_repo(tmp_path)
    claims_path = repo / "state" / "claims.yaml"
    doc = yaml.safe_load(claims_path.read_text(encoding="utf-8"))
    del doc["claims"][0]["n"]
    del doc["claims"][0]["ci_low"]
    claims_path.write_text(yaml.safe_dump(doc, sort_keys=False), encoding="utf-8")

    rc, res = _run_verify(repo)
    assert rc == 1
    codes = {e["code"] for e in res["errors"]}
    assert "MISSING_OR_INVALID_N" in codes
    assert "MISSING_CONFIDENCE_INTERVAL" in codes


def test_fault_inverted_ci_bounds_rejected(tmp_path: Path):
    repo = _copy_repo(tmp_path)
    claims_path = repo / "state" / "claims.yaml"
    doc = yaml.safe_load(claims_path.read_text(encoding="utf-8"))
    doc["claims"][0]["ci_low"] = 0.900
    doc["claims"][0]["ci_high"] = 0.800
    claims_path.write_text(yaml.safe_dump(doc, sort_keys=False), encoding="utf-8")

    rc, res = _run_verify(repo)
    assert rc == 1
    assert any(e["code"] == "INVERTED_CI_BOUNDS" for e in res["errors"])


def test_fault_equal_score_hidden_case_swap_regression_caught(tmp_path: Path):
    repo = _copy_repo(tmp_path)
    base = repo / "artifacts" / "sample_summary.json"
    swapped = tmp_path / "swapped_candidate.json"
    data = json.loads(base.read_text(encoding="utf-8"))
    # Equal aggregate pass rate (8/10 -> 8/10): fix trace-09, break trace-08!
    for case in data["cases"]:
        if case["case_id"] == "trace-09":
            case["pass"] = True
            case["score"] = 0.80
        elif case["case_id"] == "trace-08":
            case["pass"] = False
            case["score"] = 0.40
    swapped.write_text(json.dumps(data, indent=2), encoding="utf-8")

    rc, res = _run_diff(base, swapped)
    assert rc == 1
    assert res["verdict"] == "REGRESSION"
    assert res["hidden_swap_detected"] is True
    assert res["baseline"]["passed"] == res["candidate"]["passed"] == 8
    assert res["fixed"] == ["trace-09"]
    assert res["regressed"] == ["trace-08"]


def test_plausible_but_different_interval_rejected(tmp_path: Path):
    repo = _copy_repo(tmp_path)
    path = repo / "state" / "claims.yaml"
    doc = yaml.safe_load(path.read_text(encoding="utf-8"))
    doc["claims"][0]["ci_low"] = 0.700  # Still brackets the estimate.
    path.write_text(yaml.safe_dump(doc), encoding="utf-8")

    rc, res = _run_verify(repo)
    assert rc == 1
    assert any(e["code"] == "ARTIFACT_CI_MISMATCH" for e in res["errors"])


def test_wrong_run_metadata_rejected_even_with_fresh_digest(tmp_path: Path):
    repo = _copy_repo(tmp_path)
    path = repo / "artifacts" / "sample_summary.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    data["seed"] += 1
    data["study_id"] = "different-study"
    data["metrics"]["hit_rate"]["n"] = "unknown"
    path.write_text(json.dumps(data), encoding="utf-8")
    claims = repo / "state" / "claims.yaml"
    doc = yaml.safe_load(claims.read_text(encoding="utf-8"))
    for claim in doc["claims"]:
        claim["artifact_sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
    claims.write_text(yaml.safe_dump(doc), encoding="utf-8")

    rc, res = _run_verify(repo)
    assert rc == 1
    codes = {e["code"] for e in res["errors"]}
    assert {"SEED_MISMATCH", "STUDY_ID_MISMATCH", "SAMPLE_SIZE_MISMATCH"} <= codes
    assert "ARTIFACT_SHA256_MISMATCH" not in codes


def test_missing_or_invalid_score_cannot_hide_a_drop(tmp_path: Path):
    base = REPO_ROOT / "artifacts" / "sample_summary.json"
    candidate = tmp_path / "candidate.json"
    data = json.loads(base.read_text(encoding="utf-8"))
    case = data["cases"][0]
    del case["score"]
    for change in ({}, {"score": False}, {"score": float("nan")}):
        case.update(change)
        candidate.write_text(json.dumps(data), encoding="utf-8")
        proc = subprocess.run(
            [sys.executable, str(CHECK_REGRESSION), "--baseline", str(base), "--candidate", str(candidate)],
            capture_output=True, text=True,
        )
        assert proc.returncode == 2
        assert case["case_id"] in proc.stderr and "score" in proc.stderr


def test_reordered_cases_within_score_tolerance_allowed(tmp_path: Path):
    base = REPO_ROOT / "artifacts" / "sample_summary.json"
    candidate = tmp_path / "candidate.json"
    data = json.loads(base.read_text(encoding="utf-8"))
    data["cases"].reverse()
    data["cases"][0]["score"] -= 1e-10
    candidate.write_text(json.dumps(data), encoding="utf-8")
    rc, res = _run_diff(base, candidate)
    assert rc == 0 and res["verdict"] == "OK"
