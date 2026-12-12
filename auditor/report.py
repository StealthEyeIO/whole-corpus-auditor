"""Stage 4: REPORT.

Writes two files into the output directory:
- audit_report.md: verified findings only, each with its citations.
- verification_ledger.json: claimed vs verified vs dropped counts,
  plus a per-finding verdict and reasons for every claimed finding.
"""

import json
import os


def build_ledger(verdicts, meta):
    claimed = len(verdicts)
    verified = sum(1 for v in verdicts if v["status"] == "verified")
    dropped = claimed - verified
    ledger = {
        "meta": meta,
        "counts": {"claimed": claimed, "verified": verified, "dropped": dropped},
        "verdicts": [
            {
                "type": (v["finding"].get("type") if isinstance(v["finding"], dict) else None),
                "record_ids": (v["finding"].get("record_ids") if isinstance(v["finding"], dict) else None),
                "claim": (v["finding"].get("claim") if isinstance(v["finding"], dict) else None),
                "status": v["status"],
                "reasons": v["reasons"],
            }
            for v in verdicts
        ],
    }
    return ledger


def render_report(verified, ledger):
    counts = ledger["counts"]
    meta = ledger["meta"]
    lines = []
    lines.append("# Whole-Corpus Audit Report")
    lines.append("")
    lines.append("Corpus records: %s" % meta.get("record_count"))
    lines.append("Estimated packed tokens (chars/4, an estimate): %s" % meta.get("estimated_tokens"))
    lines.append("Mode: %s" % meta.get("mode"))
    lines.append("Model: %s" % meta.get("model"))
    lines.append("")
    lines.append("Findings claimed: %d" % counts["claimed"])
    lines.append("Findings verified: %d" % counts["verified"])
    lines.append("Findings dropped: %d" % counts["dropped"])
    lines.append("")
    lines.append("Only verified findings are listed below. Dropped findings "
                 "are counted above and listed with reasons in "
                 "verification_ledger.json.")
    lines.append("")
    lines.append("## Verified findings")
    lines.append("")
    if not verified:
        lines.append("None.")
        lines.append("")
    for i, finding in enumerate(verified, start=1):
        lines.append("### %d. %s" % (i, finding.get("type", "unknown")))
        lines.append("")
        lines.append("Claim: %s" % finding.get("claim", ""))
        lines.append("")
        lines.append("Severity: %s" % finding.get("severity", ""))
        lines.append("")
        lines.append("Records: %s" % ", ".join(str(r) for r in finding.get("record_ids", [])))
        lines.append("")
        lines.append("Citations:")
        lines.append("")
        quotes = finding.get("quotes") or {}
        for rid, quote in quotes.items():
            lines.append('- Record %s: "%s"' % (rid, quote))
        lines.append("")
    return "\n".join(lines)


def write_outputs(out_dir, verified, verdicts, meta):
    os.makedirs(out_dir, exist_ok=True)
    ledger = build_ledger(verdicts, meta)
    report_path = os.path.join(out_dir, "audit_report.md")
    ledger_path = os.path.join(out_dir, "verification_ledger.json")
    with open(report_path, "w", encoding="utf-8") as handle:
        handle.write(render_report(verified, ledger))
    with open(ledger_path, "w", encoding="utf-8") as handle:
        json.dump(ledger, handle, indent=2, ensure_ascii=False)
        handle.write("\n")
    return report_path, ledger_path, ledger
