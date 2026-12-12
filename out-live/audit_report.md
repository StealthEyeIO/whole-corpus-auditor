# Whole-Corpus Audit Report

Corpus records: 300
Estimated packed tokens (chars/4, an estimate): 52356
Mode: live
Model: subq-savant-1.4

Findings claimed: 20
Findings verified: 20
Findings dropped: 0

Only verified findings are listed below. Dropped findings are counted above and listed with reasons in verification_ledger.json.

## Verified findings

### 1. contested_attribution

Claim: The Portside warehouse fire (incident 001) is attributed to a utility operator in demo-0001 and to a cultural institution in demo-0286.

Severity: high

Records: demo-0001, demo-0286

Citations:

- Record demo-0001: ""actor_type": "utility_operator""
- Record demo-0286: ""actor_type": "cultural_institution""

### 2. contested_attribution

Claim: The Portside bridge inspection (incident 002) is attributed to a civic group in demo-0002 and to a health provider in demo-0287.

Severity: high

Records: demo-0002, demo-0287

Citations:

- Record demo-0002: ""actor_type": "civic_group""
- Record demo-0287: ""actor_type": "health_provider""

### 3. contested_attribution

Claim: The Portside road closure (incident 003) is attributed to a cultural institution in demo-0003 and to a state actor in demo-0288.

Severity: high

Records: demo-0003, demo-0288

Citations:

- Record demo-0003: ""actor_type": "cultural_institution""
- Record demo-0288: ""actor_type": "state_actor""

### 4. contested_attribution

Claim: The Portside public ceremony (incident 004) is attributed to a civic group in demo-0004 and to a utility operator in demo-0289.

Severity: high

Records: demo-0004, demo-0289

Citations:

- Record demo-0004: ""actor_type": "civic_group""
- Record demo-0289: ""actor_type": "utility_operator""

### 5. contested_attribution

Claim: The Portside power outage (incident 005) is attributed to a transport operator in demo-0005 and to a state actor in demo-0290.

Severity: high

Records: demo-0005, demo-0290

Citations:

- Record demo-0005: ""actor_type": "transport_operator""
- Record demo-0290: ""actor_type": "state_actor""

### 6. contested_attribution

Claim: The Portside ferry suspension (incident 006) is attributed to a civic group in demo-0006 and to an unknown actor in demo-0291.

Severity: high

Records: demo-0006, demo-0291

Citations:

- Record demo-0006: ""actor_type": "civic_group""
- Record demo-0291: ""actor_type": "unknown""

### 7. timeline_contradiction

Claim: Milltown ferry suspension incident 021 is dated 2024-03-30 in demo-0021 and 2024-06-10 in demo-0292.

Severity: high

Records: demo-0021, demo-0292

Citations:

- Record demo-0021: ""date": "2024-03-30""
- Record demo-0292: ""date": "2024-06-10""

### 8. timeline_contradiction

Claim: Milltown clinic opening incident 022 is dated 2024-07-11 in demo-0022 and 2024-09-07 in demo-0293.

Severity: high

Records: demo-0022, demo-0293

Citations:

- Record demo-0022: ""date": "2024-07-11""
- Record demo-0293: ""date": "2024-09-07""

### 9. timeline_contradiction

Claim: Milltown festival parade incident 023 is dated 2024-05-16 in demo-0023 and 2024-07-15 in demo-0294.

Severity: high

Records: demo-0023, demo-0294

Citations:

- Record demo-0023: ""date": "2024-05-16""
- Record demo-0294: ""date": "2024-07-15""

### 10. timeline_contradiction

Claim: Milltown archive donation incident 024 is dated 2024-01-12 in demo-0024 and 2024-03-04 in demo-0295.

Severity: high

Records: demo-0024, demo-0295

Citations:

- Record demo-0024: ""date": "2024-01-12""
- Record demo-0295: ""date": "2024-03-04""

### 11. grade_inconsistency

Claim: Hillcrest warehouse fire incident 031 carries evidence grade B in demo-0031 and grade C in demo-0296.

Severity: medium

Records: demo-0031, demo-0296

Citations:

- Record demo-0031: ""evidence_grade": "B""
- Record demo-0296: ""evidence_grade": "C""

### 12. grade_inconsistency

Claim: Hillcrest bridge inspection incident 032 carries evidence grade B in demo-0032 and grade A in demo-0297.

Severity: medium

Records: demo-0032, demo-0297

Citations:

- Record demo-0032: ""evidence_grade": "B""
- Record demo-0297: ""evidence_grade": "A""

### 13. grade_inconsistency

Claim: Hillcrest road closure incident 033 carries evidence grade C in demo-0033 and grade A in demo-0298.

Severity: medium

Records: demo-0033, demo-0298

Citations:

- Record demo-0033: ""evidence_grade": "C""
- Record demo-0298: ""evidence_grade": "A""

### 14. grade_inconsistency

Claim: Hillcrest public ceremony incident 034 carries evidence grade A in demo-0034 and grade C in demo-0299.

Severity: medium

Records: demo-0034, demo-0299

Citations:

- Record demo-0034: ""evidence_grade": "A""
- Record demo-0299: ""evidence_grade": "C""

### 15. grade_inconsistency

Claim: Hillcrest power outage incident 035 carries evidence grade A in demo-0035 and grade C in demo-0300.

Severity: medium

Records: demo-0035, demo-0300

Citations:

- Record demo-0035: ""evidence_grade": "A""
- Record demo-0300: ""evidence_grade": "C""

### 16. shared_source_anomaly

Claim: A school vote (demo-0011) and a convoy movement (demo-0012) are different events but cite the same source.

Severity: medium

Records: demo-0011, demo-0012

Citations:

- Record demo-0011: ""sources": ["https://example.org/demo-shared-1"]"
- Record demo-0012: ""sources": ["https://example.org/demo-shared-1"]"

### 17. shared_source_anomaly

Claim: A storm damage survey (demo-0013) and a rail service delay (demo-0014) are different events but cite the same source.

Severity: medium

Records: demo-0013, demo-0014

Citations:

- Record demo-0013: ""sources": ["https://example.org/demo-shared-2"]"
- Record demo-0014: ""sources": ["https://example.org/demo-shared-2"]"

### 18. shared_source_anomaly

Claim: A Portside market reopening (demo-0015) and a Milltown warehouse fire (demo-0016) are different events but cite the same source.

Severity: medium

Records: demo-0015, demo-0016

Citations:

- Record demo-0015: ""sources": ["https://example.org/demo-shared-3"]"
- Record demo-0016: ""sources": ["https://example.org/demo-shared-3"]"

### 19. shared_source_anomaly

Claim: A Milltown bridge inspection (demo-0017) and a Milltown road closure (demo-0018) are different events but cite the same source.

Severity: medium

Records: demo-0017, demo-0018

Citations:

- Record demo-0017: ""sources": ["https://example.org/demo-shared-4"]"
- Record demo-0018: ""sources": ["https://example.org/demo-shared-4"]"

### 20. shared_source_anomaly

Claim: A Milltown public ceremony (demo-0019) and a Milltown power outage (demo-0020) are different events but cite the same source.

Severity: medium

Records: demo-0019, demo-0020

Citations:

- Record demo-0019: ""sources": ["https://example.org/demo-shared-5"]"
- Record demo-0020: ""sources": ["https://example.org/demo-shared-5"]"
