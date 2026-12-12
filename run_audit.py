#!/usr/bin/env python3
"""CLI for the Whole-Corpus Auditor.

Usage:
  python3 run_audit.py --corpus examples/sample_corpus.jsonl --out out --offline
  python3 run_audit.py --corpus data.jsonl --out out   (live, via the
  custom.subq connector helper, which carries the registered key)
"""

import argparse
import sys

from auditor import savant
from auditor.workflow import run_audit


def main(argv=None):
    parser = argparse.ArgumentParser(description="Whole-Corpus Auditor")
    parser.add_argument("--corpus", required=True, help="Path to a JSONL, JSON array, or CSV corpus")
    parser.add_argument("--dictionary", default=None, help="Optional data-dictionary text file")
    parser.add_argument("--out", required=True, help="Output directory")
    parser.add_argument("--offline", action="store_true",
                        help="Use examples/sample_findings.json instead of calling Savant")
    parser.add_argument("--model", default=savant.DEFAULT_MODEL,
                        help="Savant model (default: subq-savant-1.4)")
    args = parser.parse_args(argv)

    try:
        result = run_audit(
            corpus_path=args.corpus,
            out_dir=args.out,
            dictionary_path=args.dictionary,
            offline=args.offline,
            model=args.model,
        )
    except Exception as exc:
        print("ERROR: %s" % exc)
        return 1

    counts = result["ledger"]["counts"]
    print("Records packed: %d" % len(result["records"]))
    print("Estimated packed tokens (chars/4, an estimate): %d" % result["estimated_tokens"])
    print("Mode: %s" % ("offline" if args.offline else "live"))
    print("Findings claimed: %d" % counts["claimed"])
    print("Findings verified: %d" % counts["verified"])
    print("Findings dropped: %d" % counts["dropped"])
    print("Report: %s" % result["report_path"])
    print("Ledger: %s" % result["ledger_path"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
