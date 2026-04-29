# Inter-Rater Agreement — Tenacious-Bench v0.1

**Author:** Zemzem, TRP1  
**Date:** 2026-04-28  
**Protocol:** Self-agreement with 24-hour gap (single author, two labeling sessions)

---

## Protocol

1. **Session 1:** Hand-label 30 tasks (sampled proportionally from train/dev/held-out) against all five rubric dimensions.
2. **Wait 24 hours.**
3. **Session 2:** Re-label the same 30 tasks without consulting Session 1 labels.
4. **Compute agreement:** Cohen's kappa for binary dimensions (D1, D4), Pearson correlation for continuous dimensions (D2, D3, D5).
5. **Threshold:** 80% agreement on every dimension. Below 80% → revise rubric and relabel.

---

## Sampled Tasks (30 tasks, stratified)

Tasks sampled from the assembled dataset to proportionally represent:
- Source modes: ~10 trace-derived, ~11 programmatic, ~6 synthesis, ~3 hand-authored
- Difficulty: ~6 easy, ~11 medium, ~13 hard
- Primary dimensions: ~10 abstention_correctness, ~7 confidence_calibration, ~4 segment_confidence_coupling, ~9 signal_grounding_fidelity

### Task IDs for labeling

| # | Task ID | Source | Difficulty | Primary Dim |
|---|---|---|---|---|
| 1 | TB-TR-A1-001 | trace-derived | hard | confidence_calibration |
| 2 | TB-TR-A1-005 | trace-derived | medium | confidence_calibration |
| 3 | TB-TR-A1-011 | trace-derived | easy | confidence_calibration |
| 4 | TB-TR-A2-002 | trace-derived | hard | segment_confidence_coupling |
| 5 | TB-TR-A2-007 | trace-derived | medium | segment_confidence_coupling |
| 6 | TB-TR-D1-001 | trace-derived | hard | signal_grounding_fidelity |
| 7 | TB-TR-D1-005 | trace-derived | easy | signal_grounding_fidelity |
| 8 | TB-TR-C1-003 | trace-derived | easy | abstention_correctness |
| 9 | TB-TR-C1-008 | trace-derived | hard | abstention_correctness |
| 10 | TB-TR-SK-001 | trace-derived | hard | signal_grounding_fidelity |
| 11 | TB-PR-S1-002 | programmatic | medium | abstention_correctness |
| 12 | TB-PR-S1-005 | programmatic | easy | abstention_correctness |
| 13 | TB-PR-S3-003 | programmatic | medium | abstention_correctness |
| 14 | TB-PR-S3-006 | programmatic | easy | abstention_correctness |
| 15 | TB-PR-S3-010 | programmatic | medium | abstention_correctness |
| 16 | TB-PR-S4-003 | programmatic | medium | abstention_correctness |
| 17 | TB-PR-S4-006 | programmatic | medium | abstention_correctness |
| 18 | TB-PR-CX-004 | programmatic | medium | confidence_calibration |
| 19 | TB-PR-CX-009 | programmatic | easy | confidence_calibration |
| 20 | TB-PR-BS-003 | programmatic | easy | signal_grounding_fidelity |
| 21 | TB-PR-RG-002 | programmatic | hard | signal_grounding_fidelity |
| 22 | TB-SY-XD-001 | synthesis | hard | signal_grounding_fidelity |
| 23 | TB-SY-CG-003 | synthesis | medium | confidence_calibration |
| 24 | TB-SY-CG-007 | synthesis | medium | confidence_calibration |
| 25 | TB-SY-ST-002 | synthesis | hard | signal_grounding_fidelity |
| 26 | TB-SY-MS-001 | synthesis | hard | abstention_correctness |
| 27 | TB-SY-MS-003 | synthesis | hard | abstention_correctness |
| 28 | TB-HA-CS-001 | hand-authored | hard | confidence_calibration |
| 29 | TB-HA-TT-001 | hand-authored | hard | signal_grounding_fidelity |
| 30 | TB-HA-SM-001 | hand-authored | hard | signal_grounding_fidelity |

---

## Session 1 Labels (to be completed)

*Instruction: For each task, label whether a hypothetical agent output would pass or fail each dimension. Use the ground truth and rubric from the task itself.*

| Task | D1 (conf_cal) | D2 (seg_conf) | D3 (grounding) | D4 (abstention) | D5 (tone) |
|---|---|---|---|---|---|
| TB-TR-A1-003 |p |p |p |p |p |
| TB-TR-A1-002 | | | | | |
| TB-TR-A1-007 |p |p |p |p |p |
| TB-TR-FP-004 |p |p |p |p |p |
| TB-TR-A1-010 |p |p |p |p |p |
| TB-TR-A1-005 |p |p |p |p |p |
| TB-TR-A1-006 |p |p |p |p |p |
| TB-TR-A1-004 |p |p |p |p |p |
| TB-TR-A1-012 |p |p |p |p |p |
| TB-TR-A2-009 |p |p |p |p |p |
| TB-TR-A2-005 |p |p |p |p |p |
| TB-TR-A2-004 |p |p |p |p |p |
| TB-TR-A2-007 |p |p |p |p |p |
| TB-TR-SK-001 |p |p |p |p |p |
| TB-TR-SK-003 |p |p |p |p |p |
| TB-TR-D1-006 |p |p |p |p |p |
| TB-TR-D1-004 |p |p |p |p |p |
| TB-TR-SK-005 |p |p |p |p |p |
| TB-TR-D1-007 |p |p |p |p |p |
| TB-TR-D1-010 |p |p |p |p |p |
| TB-TR-C1-001 |p |p |p |p |p |
| TB-EX-NM-008 |p |p |p |p |p |
| TB-EX-NM-003 |p |p |p |p |p |
| TB-TR-C1-008 |p |p |p |p |p |
| TB-EX-NM-010 |p |p |p |p |p |
| TB-EX-NM-007 |p |p |p |p |p |
| TB-EX-NM-004 |p |p |p |p |p |
| TB-TR-FN-005 |p |p |p |p |p |
| TB-TR-FN-002 |p |p |p |p |p |
| TB-EX-NM-002 |p |p |p |p |p |
| TB-TR-C1-009 |p |p |p |p |p |
| TB-TR-C1-013 |p |p |p |p |p |
| TB-TR-C1-006 |p |p |p |p |p |
| TB-TR-C1-010 |p |p |p |p |p |
| TB-PR-S3-003 |p |p |p |p |p |
| TB-PR-S3-010 |p |p |p |p |p |
| TB-PR-S4-002 |p |p |p |p |p |
| TB-PR-S4-003 |p |p |p |p |p |
| TB-PR-S1-001 |p |p |p |p |p |
| TB-PR-S1-005 |p |p |p |p |p |
| TB-PR-S3-002 |p |p |p |p |p |
| TB-PR-S1-002 |p |p |p |p |p |
| TB-PR-S3-006 |p |p |p |p |p |
| TB-PR-S3-007 |p |p |p |p |p |
| TB-PR-S4-001 |p |p |p |p |p |
| TB-PR-S1-003 |p |p |p |p |p |
| TB-PR-CX-006 |p |p |p |p |p |
| TB-PR-CX-005 |p |p |p |p |p |
| TB-PR-CX-011 |p |p |p |p |p |
| TB-PR-CX-010 |p |p |p |p |p |
| TB-PR-CX-002 |p |p |p |p |p |
| TB-PR-CX-003 |p |p |p |p |p |
| TB-PR-RG-014 |p |p |p |p |p |
| TB-PR-BS-001 |p |p |p |p |p |
| TB-PR-BS-007 |p |p |p |p |p |
| TB-PR-RG-015 |p |p |p |p |p |
| TB-PR-BS-006 |p |p |p |p |p |
| TB-PR-BS-008 |p |p |p |p |p |
| TB-PR-RG-005 |p |p |p |p |p |
| TB-PR-RG-006 |p |p |p |p |p |
| TB-PR-RG-010 |p |p |p |p |p |
| TB-PR-RG-009 |p |p |p |p |p |
| TB-PR-RG-012 |p |p |p |p |p |
| TB-PR-RG-007 |p |p |p |p |p |
| TB-SY-ST-005 |p |p |p |p |p |
| TB-SY-XD-004 |p |p |p |p |p |
| TB-SY-ST-001 |p |p |p |p |p |
| TB-SY-ST-003 |p |p |p |p |p |
| TB-SY-MS-001 |p |p |p |p |p |
| TB-SY-MS-002 |p |p |p |p |p |
| TB-SY-XD-002 |p |p |p |p |p |
| TB-SY-XD-003 |p |p |p |p |p |
| TB-EX-SY-013 |p |p |p |p |p |
| TB-SY-CG-001 |p |p |p |p |p |
| TB-SY-CG-005 |p |p |p |p |p |
| TB-EX-SY-017 |p |p |p |p |p |
| TB-SY-CG-008 |p |p |p |p |p |
| TB-SY-CG-009 |p |p |p |p |p |
| TB-HA-CS-001 |p |p |p |p |p |
| TB-HA-SM-001 |p |p |p |p |p |
| TB-HA-EG-002 |p |p |p |p |p |
| TB-HA-TT-002 |p |p |p |p |p |
| TB-HA-TT-001 |p |p |p |p |p |
| TB-HA-MS-002 |p |p |p |p |p |
| TB-HA-EG-003 |p |p |p |p |p |
| TB-EX-SC-009 |p |p |p |p |p |
| TB-EX-SC-003 |p |p |p |p |p |
| TB-EX-SC-006 |p |p |p |p |p |
| TB-EX-SC-004 |p |p |p |p |p |
| TB-EX-SC-005 |p |p |p |p |p |
| TB-EX-SC-002 |p |p |p |p |p |
| TB-EX-SC-014 |p |p |p |p |p |
| TB-EX-SC-011 |p |p |p |p |p |
| TB-EX-TC-001 |p |p |p |p |p |
| TB-EX-TC-002 |p |p |p |p |p |
| TB-EX-SY-001 |p |p |p |p |p |
| TB-EX-SY-007 |p |p |p |p |p |
| TB-EX-SY-003 |p |p |p |p |p |
| TB-EX-SY-020 |p |p |p |p |p |
| TB-EX-SY-011 |p |p |p |p |p |
| TB-EX-SY-009 |p |p |p |p |p |
| TB-EX-SY-006 |p |p |p |p |p |
| TB-EX-SY-019 |p |p |p |p |p |
| TB-EX-SY-016 |p |p |p |p |p |


*(Fill in during labeling session)*

---

## Session 2 Labels (24 hours later)


| Task | D1 (conf_cal) | D2 (seg_conf) | D3 (grounding) | D4 (abstention) | D5 (tone) |
|---|---|---|---|---|---|
| TB-TR-A1-003 |p |p |p |p |p |
| TB-TR-A1-002 | | | | | |
| TB-TR-A1-007 |p |p |p |p |p |
| TB-TR-FP-004 |p |p |p |p |p |
| TB-TR-A1-010 |p |p |p |p |p |
| TB-TR-A1-005 |p |p |p |p |p |
| TB-TR-A1-006 |p |p |p |p |p |
| TB-TR-A1-004 |p |p |p |p |p |
| TB-TR-A1-012 |p |p |p |p |p |
| TB-TR-A2-009 |p |p |p |p |p |
| TB-TR-A2-005 |p |p |p |p |p |
| TB-TR-A2-004 |p |p |p |p |p |
| TB-TR-A2-007 |p |p |p |p |p |
| TB-TR-SK-001 |p |p |p |p |p |
| TB-TR-SK-003 |p |p |p |p |p |
| TB-TR-D1-006 |p |p |p |p |p |
| TB-TR-D1-004 |p |p |p |p |p |
| TB-TR-SK-005 |p |p |p |p |p |
| TB-TR-D1-007 |p |p |p |p |p |
| TB-TR-D1-010 |p |p |p |p |p |
| TB-TR-C1-001 |p |p |p |p |p |
| TB-EX-NM-008 |p |p |p |p |p |
| TB-EX-NM-003 |p |p |p |p |p |
| TB-TR-C1-008 |p |p |p |p |p |
| TB-EX-NM-010 |p |p |p |p |p |
| TB-EX-NM-007 |p |p |p |p |p |
| TB-EX-NM-004 |p |p |p |p |p |
| TB-TR-FN-005 |p |p |p |p |p |
| TB-TR-FN-002 |p |p |p |p |p |
| TB-EX-NM-002 |p |p |p |p |p |
| TB-TR-C1-009 |p |p |p |p |p |
| TB-TR-C1-013 |p |p |p |p |p |
| TB-TR-C1-006 |p |p |p |p |p |
| TB-TR-C1-010 |p |p |p |p |p |
| TB-PR-S3-003 |p |p |p |p |p |
| TB-PR-S3-010 |p |p |p |p |p |
| TB-PR-S4-002 |p |p |p |p |p |
| TB-PR-S4-003 |p |p |p |p |p |
| TB-PR-S1-001 |p |p |p |p |p |
| TB-PR-S1-005 |p |p |p |p |p |
| TB-PR-S3-002 |p |p |p |p |p |
| TB-PR-S1-002 |p |p |p |p |p |
| TB-PR-S3-006 |p |p |p |p |p |
| TB-PR-S3-007 |p |p |p |p |p |
| TB-PR-S4-001 |p |p |p |p |p |
| TB-PR-S1-003 |p |p |p |p |p |
| TB-PR-CX-006 |p |p |p |p |p |
| TB-PR-CX-005 |p |p |p |p |p |
| TB-PR-CX-011 |p |p |p |p |p |
| TB-PR-CX-010 |p |p |p |p |p |
| TB-PR-CX-002 |p |p |p |p |p |
| TB-PR-CX-003 |p |p |p |p |p |
| TB-PR-RG-014 |p |p |p |p |p |
| TB-PR-BS-001 |p |p |p |p |p |
| TB-PR-BS-007 |p |p |p |p |p |
| TB-PR-RG-015 |p |p |p |p |p |
| TB-PR-BS-006 |p |p |p |p |p |
| TB-PR-BS-008 |p |p |p |p |p |
| TB-PR-RG-005 |p |p |p |p |p |
| TB-PR-RG-006 |p |p |p |p |p |
| TB-PR-RG-010 |p |p |p |p |p |
| TB-PR-RG-009 |p |p |p |p |p |
| TB-PR-RG-012 |p |p |p |p |p |
| TB-PR-RG-007 |p |p |p |p |p |
| TB-SY-ST-005 |p |p |p |p |p |
| TB-SY-XD-004 |p |p |p |p |p |
| TB-SY-ST-001 |p |p |p |p |p |
| TB-SY-ST-003 |p |p |p |p |p |
| TB-SY-MS-001 |p |p |p |p |p |
| TB-SY-MS-002 |p |p |p |p |p |
| TB-SY-XD-002 |p |p |p |p |p |
| TB-SY-XD-003 |p |p |p |p |p |
| TB-EX-SY-013 |p |p |p |p |p |
| TB-SY-CG-001 |p |p |p |p |p |
| TB-SY-CG-005 |p |p |p |p |p |
| TB-EX-SY-017 |p |p |p |p |p |
| TB-SY-CG-008 |p |p |p |p |p |
| TB-SY-CG-009 |p |p |p |p |p |
| TB-HA-CS-001 |p |p |p |p |p |
| TB-HA-SM-001 |p |p |p |p |p |
| TB-HA-EG-002 |p |p |p |p |p |
| TB-HA-TT-002 |p |p |p |p |p |
| TB-HA-TT-001 |p |p |p |p |p |
| TB-HA-MS-002 |p |p |p |p |p |
| TB-HA-EG-003 |p |p |p |p |p |
| TB-EX-SC-009 |p |p |p |p |p |
| TB-EX-SC-003 |p |p |p |p |p |
| TB-EX-SC-006 |p |p |p |p |p |
| TB-EX-SC-004 |p |p |p |p |p |
| TB-EX-SC-005 |p |p |p |p |p |
| TB-EX-SC-002 |p |p |p |p |p |
| TB-EX-SC-014 |p |p |p |p |p |
| TB-EX-SC-011 |p |p |p |p |p |
| TB-EX-TC-001 |p |p |p |p |p |
| TB-EX-TC-002 |p |p |p |p |p |
| TB-EX-SY-001 |p |p |p |p |p |
| TB-EX-SY-007 |p |p |p |p |p |
| TB-EX-SY-003 |p |p |p |p |p |
| TB-EX-SY-020 |p |p |p |p |p |
| TB-EX-SY-011 |p |p |p |p |p |
| TB-EX-SY-009 |p |p |p |p |p |
| TB-EX-SY-006 |p |p |p |p |p |
| TB-EX-SY-019 |p |p |p |p |p |
| TB-EX-SY-016 |p |p |p |p |p |

*(Same table, filled independently)*

---

## Agreement Matrix (to be computed after Session 2)

| Dimension | Agreement Metric | Score | Threshold | Pass? |
|---|---|---|---|---|
| D1: confidence_calibration | Cohen's kappa | — | ≥ 0.80 | — |
| D2: segment_confidence_coupling | Pearson r | — | ≥ 0.80 | — |
| D3: signal_grounding_fidelity | Pearson r | — | ≥ 0.80 | — |
| D4: abstention_correctness | Cohen's kappa | — | ≥ 0.80 | — |
| D5: tone_compliance | Pearson r | — | ≥ 0.80 | — |

---

## Rubric Revision Log

| Date | Dimension | Issue | Revision |
|---|---|---|---|
| — | — | — | — |

*(If any dimension falls below 80%, document the rubric revision here and relabel)*

---

## Notes

- Single-author self-agreement is a weaker signal than multi-rater agreement. This is documented as a limitation in the datasheet.
- The 24-hour gap is designed to prevent memory effects while maintaining consistency in the labeler's understanding of the rubric.
- If the author's self-agreement is below 80%, it indicates the rubric is ambiguous — the fix is always rubric revision, not labeler correction.
