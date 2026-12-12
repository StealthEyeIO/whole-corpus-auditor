"""Stage 3: VERIFY.

Deterministic checks. No model is used in this stage.

For every finding, the verifier checks:
(a) Every cited record id exists in the corpus.
    Proves: the citation points at a real record.
    Does not prove: the claim about that record is true.
(b) Every quoted string appears verbatim in the cited record's
    serialized text (see pack.serialize_record).
    Proves: the quoted words are really in that record.
    Does not prove: the quote supports the claim, or that the quote
    was not taken out of context.
(c) Type-specific checks:
    - grade_inconsistency: the cited records' grade fields
      (``evidence_grade``, falling back to ``grade``) actually differ.
      Proves: the grades are not identical.
      Does not prove: the grades should have been the same.
    - duplicate_or_conflicting_record: the cited records share at
      least one source URL, OR their normalized title token sets
      overlap at or above DUPLICATE_TOKEN_THRESHOLD (Jaccard
      similarity). Normalized titles are lowercased alphanumeric
      tokens with a small stopword list removed.
      Proves: the records are textually related by title or source.
      Does not prove: the records describe the same incident.

Findings that fail any check are dropped and counted. They are never
silently removed: every dropped finding appears in the ledger with
its reasons.
"""

import re

from .pack import record_id, serialize_record

DUPLICATE_TOKEN_THRESHOLD = 0.5

STOPWORDS = {"a", "an", "the", "of", "at", "on", "in", "for", "and", "to"}

GRADE_FIELDS = ("evidence_grade", "grade")


def normalize_title_tokens(title):
    tokens = re.findall(r"[a-z0-9]+", str(title).lower())
    return set(t for t in tokens if t not in STOPWORDS)


def jaccard(set_a, set_b):
    if not set_a and not set_b:
        return 0.0
    union = set_a | set_b
    if not union:
        return 0.0
    return len(set_a & set_b) / len(union)


def record_sources(record):
    sources = record.get("sources") or []
    if isinstance(sources, str):
        return [sources]
    return [str(s) for s in sources]


def grade_value(record):
    for field in GRADE_FIELDS:
        if field in record and record[field] is not None:
            return str(record[field])
    return None


def verify_findings(findings, records):
    """Verify findings against the corpus.

    Returns (verified, verdicts) where verdicts is a list with one
    entry per claimed finding: {"finding": ..., "status": "verified"
    or "dropped", "reasons": [...]}.
    """
    by_id = {}
    for index, record in enumerate(records):
        by_id[record_id(record, index)] = record

    verified = []
    verdicts = []
    for finding in findings:
        reasons = []
        if not isinstance(finding, dict):
            verdicts.append({"finding": finding, "status": "dropped",
                             "reasons": ["finding is not a JSON object"]})
            continue
        record_ids = finding.get("record_ids") or []
        quotes = finding.get("quotes") or {}
        ftype = finding.get("type", "")

        if not record_ids:
            reasons.append("finding cites no record ids")

        # (a) cited ids exist.
        missing = [rid for rid in record_ids if str(rid) not in by_id]
        for rid in missing:
            reasons.append("cited record id does not exist: %s" % rid)

        # (b) quotes appear verbatim in the cited record.
        if not isinstance(quotes, dict) or not quotes:
            reasons.append("finding has no quotes to check")
        else:
            for rid, quote in quotes.items():
                if str(rid) not in by_id:
                    reasons.append("quote cites a record id that does not exist: %s" % rid)
                    continue
                if not isinstance(quote, str) or quote == "":
                    reasons.append("quote for record %s is empty or not a string" % rid)
                    continue
                if quote not in serialize_record(by_id[str(rid)]):
                    reasons.append(
                        "quote not found verbatim in record %s: %r" % (rid, quote))

        # (c) type-specific checks, only when the basic checks passed
        # far enough to run them.
        cited = [by_id[str(rid)] for rid in record_ids if str(rid) in by_id]
        if ftype == "grade_inconsistency" and len(cited) >= 2:
            grades = [grade_value(r) for r in cited]
            if any(g is None for g in grades):
                reasons.append("a cited record has no grade field")
            elif len(set(grades)) < 2:
                reasons.append("cited records have the same grade: %s" % grades[0])
        if ftype == "duplicate_or_conflicting_record" and len(cited) >= 2:
            shared_source = False
            source_sets = [set(record_sources(r)) for r in cited]
            for i in range(len(source_sets)):
                for j in range(i + 1, len(source_sets)):
                    if source_sets[i] & source_sets[j]:
                        shared_source = True
            best_overlap = 0.0
            token_sets = [normalize_title_tokens(r.get("title", "")) for r in cited]
            for i in range(len(token_sets)):
                for j in range(i + 1, len(token_sets)):
                    best_overlap = max(best_overlap, jaccard(token_sets[i], token_sets[j]))
            if not shared_source and best_overlap < DUPLICATE_TOKEN_THRESHOLD:
                reasons.append(
                    "duplicate check failed: no shared source and best title "
                    "token overlap %.2f is below threshold %.2f"
                    % (best_overlap, DUPLICATE_TOKEN_THRESHOLD))

        status = "verified" if not reasons else "dropped"
        if status == "verified":
            verified.append(finding)
        verdicts.append({"finding": finding, "status": status, "reasons": reasons})
    return verified, verdicts
