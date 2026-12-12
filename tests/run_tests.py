#!/usr/bin/env python3
"""Plain-python test runner. No pytest dependency.

Run: python3 tests/run_tests.py
Prints PASS/FAIL per test and a summary. Exits nonzero on failure.
"""

import json
import os
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from auditor import pack, savant, verify  # noqa: E402
from auditor.workflow import run_audit  # noqa: E402

RESULTS = []


def check(name, fn):
    try:
        fn()
    except Exception as exc:
        RESULTS.append((name, False, str(exc)))
        print("FAIL: %s (%s)" % (name, exc))
    else:
        RESULTS.append((name, True, ""))
        print("PASS: %s" % name)


def sample_records():
    return pack.load_corpus(os.path.join(ROOT, "examples", "sample_corpus.jsonl"))


def test_pack_loads_all_records_and_anchors_stable():
    records = sample_records()
    assert len(records) == 14, "expected 14 records, got %d" % len(records)
    doc1, anchors1 = pack.pack_corpus(records)
    doc2, anchors2 = pack.pack_corpus(records)
    assert anchors1 == anchors2, "anchors are not stable across runs"
    assert doc1 == doc2, "packed document is not stable across runs"
    assert anchors1[0] == {"index": 0, "record_id": "rec-001"}
    assert anchors1[-1] == {"index": 13, "record_id": "rec-014"}
    for record in records:
        assert pack.serialize_record(record) in doc1
    assert pack.estimate_tokens(doc1) == len(doc1) // 4


def test_verifier_passes_true_and_drops_bad():
    records = sample_records()
    findings = savant.load_offline_findings(
        os.path.join(ROOT, "examples", "sample_findings.json"))
    assert len(findings) == 6, "expected 6 claimed findings"
    verified, verdicts = verify.verify_findings(findings, records)
    assert len(verified) == 4, "expected 4 verified, got %d" % len(verified)
    dropped = [v for v in verdicts if v["status"] == "dropped"]
    assert len(dropped) == 2, "expected 2 dropped, got %d" % len(dropped)
    dropped_claims = " ".join(str(v["finding"].get("claim", "")) for v in dropped)
    assert "library reopening" in dropped_claims, "fabricated-quote finding was not dropped"
    assert "nonexistent record" in dropped_claims, "bad-id finding was not dropped"
    reasons = " ".join(r for v in dropped for r in v["reasons"])
    assert "quote not found verbatim" in reasons
    assert "does not exist" in reasons
    types = sorted(f["type"] for f in verified)
    assert types == ["duplicate_or_conflicting_record", "grade_inconsistency",
                     "shared_source_anomaly", "timeline_contradiction"], types


def test_report_writer_emits_both_files():
    with tempfile.TemporaryDirectory() as tmp:
        result = run_audit(
            corpus_path=os.path.join(ROOT, "examples", "sample_corpus.jsonl"),
            out_dir=tmp, offline=True)
        assert os.path.isfile(os.path.join(tmp, "audit_report.md"))
        assert os.path.isfile(os.path.join(tmp, "verification_ledger.json"))
        with open(os.path.join(tmp, "verification_ledger.json"), encoding="utf-8") as fh:
            ledger = json.load(fh)
        assert ledger["counts"] == {"claimed": 6, "verified": 4, "dropped": 2}, ledger["counts"]
        assert result["ledger"]["counts"] == ledger["counts"]


def test_offline_end_to_end_via_cli():
    with tempfile.TemporaryDirectory() as tmp:
        proc = subprocess.run(
            [sys.executable, os.path.join(ROOT, "run_audit.py"),
             "--corpus", os.path.join(ROOT, "examples", "sample_corpus.jsonl"),
             "--out", tmp, "--offline"],
            capture_output=True, text=True)
        assert proc.returncode == 0, proc.stdout + proc.stderr
        with open(os.path.join(tmp, "audit_report.md"), encoding="utf-8") as fh:
            report = fh.read()
        assert "duplicate_or_conflicting_record" in report, "planted duplicate finding missing"
        assert "rec-001" in report and "rec-002" in report
        assert "Findings claimed: 6" in report
        assert "Findings verified: 4" in report
        assert "Findings dropped: 2" in report


def test_demo_corpus_loads_and_manifest_parses():
    corpus_path = os.path.join(ROOT, "examples", "demo_corpus.jsonl")
    manifest_path = os.path.join(ROOT, "examples", "demo_corpus_manifest.json")
    assert os.path.isfile(corpus_path), "demo corpus missing; run tools/make_demo_corpus.py"
    records = pack.load_corpus(corpus_path)
    assert len(records) == 300, "expected 300 demo records, got %d" % len(records)
    with open(manifest_path, encoding="utf-8") as fh:
        manifest = json.load(fh)
    assert manifest["record_count"] == 300
    assert manifest["issue_count"] == 20, manifest["issue_count"]
    counts = {}
    ids = {pack.record_id(r, i) for i, r in enumerate(records)}
    for issue in manifest["issues"]:
        counts[issue["type"]] = counts.get(issue["type"], 0) + 1
        for rid in issue["record_ids"]:
            assert rid in ids, "manifest cites missing record %s" % rid
    assert counts == {"duplicate_or_conflicting_record": 6,
                      "shared_source_anomaly": 5,
                      "timeline_contradiction": 4,
                      "grade_inconsistency": 5}, counts
    for record in records:
        assert "context" in record and record["context"]


def test_defensive_json_parsing():
    text = "Here are the findings:\n```json\n{\"findings\": []}\n```\nDone."
    assert savant.parse_findings(text) == []


def main():
    check("pack loads all records and anchors are stable",
          test_pack_loads_all_records_and_anchors_stable)
    check("verifier passes true findings and drops fabricated-quote and bad-id findings",
          test_verifier_passes_true_and_drops_bad)
    check("report writer emits both output files", test_report_writer_emits_both_files)
    check("offline end-to-end run via run_audit.py contains the planted duplicate finding",
          test_offline_end_to_end_via_cli)
    check("demo corpus loads through pack with 300 records and manifest parses",
          test_demo_corpus_loads_and_manifest_parses)
    check("defensive JSON parsing strips fences and trailing text",
          test_defensive_json_parsing)
    passed = sum(1 for _, ok, _ in RESULTS if ok)
    print("Summary: %d/%d tests passed" % (passed, len(RESULTS)))
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    sys.exit(main())
