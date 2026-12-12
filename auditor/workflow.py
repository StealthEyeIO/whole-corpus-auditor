"""The full pipeline: PACK, ORCHESTRATE, VERIFY, REPORT."""

import os

from . import pack, savant, verify, report

DEFAULT_OFFLINE_FINDINGS = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "examples", "sample_findings.json")


def run_audit(corpus_path, out_dir, dictionary_path=None, offline=False,
              model=savant.DEFAULT_MODEL, offline_findings_path=None):
    records = pack.load_corpus(corpus_path)
    dictionary_text = None
    if dictionary_path:
        with open(dictionary_path, "r", encoding="utf-8") as handle:
            dictionary_text = handle.read()
    document, anchors = pack.pack_corpus(records, dictionary_text)
    estimated = pack.estimate_tokens(document)

    if offline:
        findings = savant.load_offline_findings(
            offline_findings_path or DEFAULT_OFFLINE_FINDINGS)
        mode = "offline"
    else:
        findings = savant.call_savant(document, model=model)
        mode = "live"

    verified, verdicts = verify.verify_findings(findings, records)
    meta = {
        "corpus": corpus_path,
        "record_count": len(records),
        "estimated_tokens": estimated,
        "mode": mode,
        "model": model,
    }
    report_path, ledger_path, ledger = report.write_outputs(
        out_dir, verified, verdicts, meta)
    return {
        "records": records,
        "anchors": anchors,
        "estimated_tokens": estimated,
        "findings": findings,
        "verified": verified,
        "verdicts": verdicts,
        "ledger": ledger,
        "report_path": report_path,
        "ledger_path": ledger_path,
    }
