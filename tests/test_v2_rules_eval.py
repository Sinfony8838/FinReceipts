"""Fresh-checkout and frozen-evidence contracts for the no-model evaluator."""

import hashlib
import json
from pathlib import Path

import pytest
from scripts import v2_rules_eval

ROOT = Path(__file__).resolve().parents[1]


def test_frozen_case_bytes_match_original_manifest():
    data = ROOT / "evals/platform_v2_20261024"
    manifest = json.loads((data / "manifest.json").read_text(encoding="utf-8"))
    for name, expected in manifest["files"].items():
        assert hashlib.sha256((data / name).read_bytes()).hexdigest() == expected, name


def test_rules_eval_creates_output_and_preserves_previous_report(tmp_path, monkeypatch):
    monkeypatch.setattr(v2_rules_eval, "ROOT", tmp_path)
    v2_rules_eval.main()
    output = tmp_path / "runs/v2-rules-evaluation.json"
    original = output.read_bytes()
    report = json.loads(original)
    assert (report["total"], report["supported"], report["missing_refusals"]) == (36, 27, 9)
    assert report["http_attempts"] == report["model_tokens"] == report["model_cost_micros"] == 0
    assert all(item["next_step"] == "DONE" for item in report["items"])
    with pytest.raises(FileExistsError):
        v2_rules_eval.main()
    assert output.read_bytes() == original
    custom = tmp_path / "new-run" / "report.json"
    v2_rules_eval.main(custom)
    assert json.loads(custom.read_bytes())["total"] == 36


def test_rules_eval_rejects_altered_evidence(tmp_path, monkeypatch):
    data = tmp_path / "data"
    data.mkdir()
    case = data / "dev.json"
    case.write_bytes(b"[]\r\n")
    (data / "manifest.json").write_text(
        json.dumps({"files": {"dev.json": hashlib.sha256(case.read_bytes()).hexdigest()}}),
        encoding="utf-8",
    )
    case.write_bytes(b"[1]\r\n")
    monkeypatch.setattr(v2_rules_eval, "ROOT", tmp_path)
    monkeypatch.setattr(v2_rules_eval, "DATA", data)
    with pytest.raises(ValueError, match=r"dev\.json"):
        v2_rules_eval.main()
    assert not (tmp_path / "runs").exists()
