"""Stage 2: ORCHESTRATE.

One SubQ Savant request containing the whole packed corpus.
Savant exposes an OpenAI-compatible API at https://api.subq.ai/v1.
The model is subq-savant-1.4 by default. Live calls go through the
custom.subq connector helper (subq_chat.py), which carries the
registered API credential; this code never sees or stores a key.
The packed prompt (system prompt plus user template) is written to a
temporary file, the helper is called with it, and the helper's JSON
response is parsed for choices[0].message.content.

No network call happens in offline mode; offline mode loads findings
from a local JSON file instead.
"""

import json
import os
import subprocess
import tempfile

HELPER = os.path.expanduser(
    "~/workspace/custom-connectors/custom.subq/bin/subq_chat.py")
DEFAULT_MODEL = "subq-savant-1.4"

FINDING_TYPES = [
    "duplicate_or_conflicting_record",
    "shared_source_anomaly",
    "timeline_contradiction",
    "grade_inconsistency",
    "contested_attribution",
]

SYSTEM_PROMPT = (
    "You are an audit orchestrator. You receive one document that "
    "contains an entire evidence corpus. Audit it for cross-record "
    "problems only: problems that are visible only when records are "
    "compared with each other. Return strict JSON only, with no "
    "commentary before or after it."
)

USER_TEMPLATE = """Audit the corpus below for cross-record problems.

Finding types you may use:
- duplicate_or_conflicting_record: the same incident entered more than once, with the same or conflicting labels.
- shared_source_anomaly: two records cite the same source for different events.
- timeline_contradiction: related records give contradictory dates or ordering for the same event.
- grade_inconsistency: similar records carry different evidence grades without a stated reason.
- contested_attribution: records attribute the same act to different actors.

Return a single JSON object of exactly this shape:
{{"findings": [{{"type": "<one of the types above>", "record_ids": ["<record id>", "..."], "claim": "<short factual claim>", "quotes": {{"<record id>": "<exact string copied from that record>"}}, "severity": "low|medium|high"}}]}}

Rules:
- Every quote must be copied exactly from the cited record.
- Cite only record ids that appear in the corpus.
- If there are no findings, return {{"findings": []}}.

CORPUS:
{corpus}
"""


def build_messages(packed_document):
    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": USER_TEMPLATE.format(corpus=packed_document)},
    ]


def extract_json_object(text):
    """Defensively extract the outermost JSON object from model text.

    Strips code fences and tolerates leading or trailing text by
    locating the first '{' and the last '}'.
    """
    cleaned = text.strip()
    if cleaned.startswith("```"):
        # Drop the first fence line and a trailing fence.
        lines = cleaned.splitlines()
        if lines and lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip().startswith("```"):
            lines = lines[:-1]
        cleaned = "\n".join(lines).strip()
    start = cleaned.find("{")
    end = cleaned.rfind("}")
    if start == -1 or end == -1 or end < start:
        raise ValueError("no JSON object found in model response")
    return json.loads(cleaned[start:end + 1])


def parse_findings(text):
    """Parse model text into a list of finding dicts."""
    data = extract_json_object(text)
    findings = data.get("findings")
    if findings is None and isinstance(data, list):
        findings = data
    if not isinstance(findings, list):
        raise ValueError("model response has no 'findings' list")
    return findings


def load_offline_findings(path):
    """Load Savant-style findings from a local JSON file (offline mode)."""
    with open(path, "r", encoding="utf-8") as handle:
        data = json.load(handle)
    if isinstance(data, dict):
        findings = data.get("findings", [])
    elif isinstance(data, list):
        findings = data
    else:
        raise ValueError("offline findings file must be an object or a list")
    if not isinstance(findings, list):
        raise ValueError("offline findings 'findings' value must be a list")
    return findings


def call_savant(packed_document, model=DEFAULT_MODEL, timeout=660):
    """Call SubQ Savant once, with the whole corpus in the request.

    Goes through the custom.subq connector helper, which carries the
    registered credential. The helper takes one prompt file as a single
    user message, so the system prompt and the user template are
    combined into one prompt text. Returns a list of finding dicts.
    """
    if not os.path.isfile(HELPER):
        raise RuntimeError(
            "SubQ connector helper not found at %s. "
            "Use --offline for the sample run." % HELPER)
    messages = build_messages(packed_document)
    prompt = messages[0]["content"] + "\n\n" + messages[1]["content"]
    fd, prompt_path = tempfile.mkstemp(prefix="wca-prompt-", suffix=".txt")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(prompt)
        try:
            proc = subprocess.run(
                ["python3", HELPER, "chat", prompt_path, model],
                capture_output=True, text=True, timeout=timeout)
        except subprocess.TimeoutExpired:
            raise RuntimeError("Savant helper timed out after %ds" % timeout)
    finally:
        os.unlink(prompt_path)
    if proc.returncode != 0:
        detail = (proc.stderr or proc.stdout or "").strip()[:500]
        raise RuntimeError("Savant helper failed (exit %d): %s"
                           % (proc.returncode, detail))
    try:
        data = json.loads(proc.stdout)
    except json.JSONDecodeError:
        raise RuntimeError("Savant helper returned non-JSON output: %s"
                           % proc.stdout[:500])
    if isinstance(data, dict) and data.get("error"):
        raise RuntimeError("Savant request failed: %s" % data["error"])
    try:
        content = data["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError):
        raise RuntimeError("Savant response has no message content: %s"
                           % json.dumps(data)[:500])
    return parse_findings(content)
