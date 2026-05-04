# issue-006 — Groq Connection Validation & APEX-301 Synthetic Dataset

**Tag:** [AFK]  
**Status:** needs-triage  
**Blocked by:** issue-001

## Description

Two housekeeping tasks that must be done before agent code starts: (1) verify the Groq API key works and latency is acceptable, (2) generate the APEX-301 synthetic dataset using Synthea as a base with 147 injected anomalies across 8 sites. Both are prerequisite data/infra tasks with no UI surface. The slice is done when the Groq test passes and `data/apex301.csv` is generated and validated.

## Acceptance Criteria

### Groq Validation
- [ ] `pytest tests/test_groq_connection.py` passes — calls `llama-3.1-8b-instant` with a simple prompt, asserts `response.choices[0].message.content` is non-empty, logs latency

### APEX-301 Dataset
- [ ] Synthea installed and runnable (`java -jar synthea...`)
- [ ] `scripts/generate_apex301.py` runs Synthea to generate 200-patient base, extracts relevant fields (patient_id, site_code, age, sex, diagnosis, vitals baseline, enrollment_date), maps to APEX-301 schema
- [ ] Error injection layer seeds exactly these 8 anomaly types: out-of-range vitals, missing required field, implausible age/diagnosis combination, duplicate patient_id, future enrollment date, invalid site_code, lab value unit mismatch, missing AE term
- [ ] 147 total anomaly instances spread non-uniformly across 8 sites (some sites cleaner than others to make Risk Agent useful later)
- [ ] Output: `data/apex301.csv` with columns: `patient_id, site_code, field_name, value, anomaly_type, anomaly_flag`
- [ ] `pytest tests/test_apex301.py` passes — asserts exactly 200 rows, 8 unique `site_code` values, ≥ 147 rows with `anomaly_flag=True`

## Test

```
tests/test_groq_connection.py
  - test_groq_llm_returns_completion
  - test_groq_latency_under_threshold (warn if > 3s)

tests/test_apex301.py
  - test_row_count_is_200
  - test_eight_unique_sites
  - test_anomaly_count_above_147
  - test_anomaly_types_all_present
```

## Out of Scope

- Loading the dataset into PostgreSQL (done per-agent when patients/sites tables are populated)
