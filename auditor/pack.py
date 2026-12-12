"""Stage 1: PACK.

Load a corpus and concatenate every record in full into one context
document. Nothing is chunked or dropped.

Supported inputs:
- JSONL: one JSON object per line.
- JSON array: a top-level list of objects.
- CSV: one row per record, header row required.

Each record gets a stable anchor: its index plus its record id.
The record id is the value of the ``id`` field when present, otherwise
``record-<index>`` is generated.
"""

import csv
import json
import os


def record_id(record, index):
    """Return a stable id for a record."""
    value = record.get("id")
    if value is None or str(value).strip() == "":
        return "record-%d" % index
    return str(value)


def serialize_record(record):
    """Serialize a record deterministically.

    This exact text is what the verifier searches for quoted strings,
    so the serialization must be stable across runs.
    """
    return json.dumps(record, sort_keys=True, ensure_ascii=False)


def load_corpus(path):
    """Load a corpus file. Returns a list of dict records."""
    ext = os.path.splitext(path)[1].lower()
    with open(path, "r", encoding="utf-8") as handle:
        text = handle.read()
    if ext == ".csv":
        records = []
        reader = csv.DictReader(text.splitlines())
        for row in reader:
            clean = {}
            for key, value in row.items():
                if key is None:
                    continue
                clean[key.strip()] = value.strip() if isinstance(value, str) else value
            # sources is a list in the other formats; split on ';' in CSV.
            if "sources" in clean and isinstance(clean["sources"], str):
                clean["sources"] = [s.strip() for s in clean["sources"].split(";") if s.strip()]
            records.append(clean)
        return records
    if ext == ".jsonl":
        records = []
        for line in text.splitlines():
            line = line.strip()
            if not line:
                continue
            if line.startswith("#"):
                continue
            records.append(json.loads(line))
        return records
    if ext == ".json":
        data = json.loads(text)
        if isinstance(data, list):
            return data
        raise ValueError("JSON corpus must be a top-level array of objects")
    # Unknown extension: try JSONL, then JSON array.
    try:
        return [json.loads(line) for line in text.splitlines() if line.strip()]
    except json.JSONDecodeError:
        data = json.loads(text)
        if isinstance(data, list):
            return data
        raise ValueError("unsupported corpus format")


def estimate_tokens(text):
    """Estimated token count. This is chars/4 and is only an estimate."""
    return int(len(text) / 4)


def pack_corpus(records, dictionary_text=None):
    """Build the single context document for the whole corpus.

    Returns (document_text, anchors) where anchors is a list of
    {"index": int, "record_id": str} in corpus order.
    """
    parts = []
    parts.append("WHOLE-CORPUS AUDIT DOCUMENT")
    parts.append("Records are included in full, in corpus order.")
    parts.append("")
    if dictionary_text:
        parts.append("=== DATA DICTIONARY ===")
        parts.append(dictionary_text.strip())
        parts.append("")
    anchors = []
    for index, record in enumerate(records):
        rid = record_id(record, index)
        anchors.append({"index": index, "record_id": rid})
        parts.append("=== RECORD index=%d id=%s ===" % (index, rid))
        parts.append(serialize_record(record))
        parts.append("")
    document = "\n".join(parts)
    return document, anchors
