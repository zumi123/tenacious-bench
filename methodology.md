# Methodology — Tenacious-Bench v0.1

**Author:** Zemzem, TRP1 · **Date:** 2026-04-28  
**Status:** Day 1 draft — schema and evaluator complete, dataset authoring begins Day 2.

---

## Path Declaration: Path B — Preference-Tuned Judge (DPO/SimPO/ORPO)

### Decision

I am training a preference-tuned judge on a small backbone (Qwen 3.5 0.8B or 2B) using LoRA via Unsloth on Colab T4. The judge will score agent outputs on Tenacious-Bench dimensions (confidence calibration, segment-confidence coupling, signal grounding fidelity, abstention correctness) and serve as a rejection-sampling gate in front of the Week 10 Conversion Engine's output.

The training algorithm will be **SimPO** (Meng, Xia, and Chen, NeurIPS 2024) — a reference-free preference optimization method. SimPO is chosen over DPO because it eliminates the reference model, halving VRAM requirements on the Colab T4 (16 GB). It is chosen over ORPO because SimPO's length-normalized reward formulation is a better fit for scoring tasks where output length varies substantially (an abstention response is 10 tokens; a full email + confidence block is 300+ tokens).

### Justification from Week 10 Evidence

Week 10 failures were **inconsistency and self-assessment failures**, not generation-quality failures.

**Probe A (trace ID: `a553180f`, all signals mocked via FakeAICorp)** demonstrated that the agent's email outputs scored 5/5 on tone and contained zero honesty violations in the batch run — generation quality was not the issue. The failure was upstream: `overall_brief_confidence` was labeled "high" when individual components were "medium" or "low." The agent produced good emails but could not tell when its own confidence assessment was wrong. A generation-quality intervention (Path A) would improve emails that were already passing; a judge (Path B) catches the inflated confidence before the email ships.

**Probe D (trace ID: `89337dd1`, WeakEvidenceAI mixed-confidence inputs)** showed the same pattern from a different angle. The system correctly fired the `weak_ai_maturity_signal` honesty flag — it detected the problem — but then ignored its own flag: `segment_confidence` stayed at the hardcoded 0.7 despite AI maturity confidence being 0.4. The agent has partial self-knowledge (it raises a flag) but no enforcement layer (the flag does not block the send). A preference-tuned judge is exactly this enforcement layer: it learns to reject outputs where the confidence label and segment confidence are inconsistent with the underlying signals.

**Probe D-1 (traces: `58d3c8bc`, `4fc962ec` — real-company probes, Wickr, Whitehill Technologies, SnapTrade, Semantica, Wit.ai)** confirmed the downstream impact: 5 of 5 real companies received false-positive leadership signals from the RSS scraper. The fix for the RSS parser was a code change (applied in Week 10). But the structural problem remains: the pipeline has no layer that asks "given the signals I have, does this output make sense?" A judge model provides exactly this layer, generalizing beyond the specific RSS bug to any future signal-source failure.

**Why not Path A:** The batch run scored 5/5 tone on 11 qualified emails and 0 honesty violations. Tone drift and formulaic phrasing — the Path A failure modes — were not observed. Training a better email generator would improve outputs that already pass the Tenacious style guide.

**Why not Path C:** Trajectory failures (locally reasonable steps compounding into bad endings) were not the dominant pattern. The Conversion Engine's pipeline is a single-pass enrichment → classification → email generation flow, not a multi-turn conversation. There is no multi-step trajectory to score step-by-step. Path C's data-prep overhead (step-level annotations on multi-turn traces) would be disproportionate to the pipeline's architecture.

### Papers Cited

- **Rafailov et al., NeurIPS 2023 (DPO)** — foundational algorithm for preference optimization. Path B builds on this.
- **Meng, Xia, and Chen, NeurIPS 2024 (SimPO)** — the reference-free variant I will use. Length normalization is critical for a judge that scores both abstention outputs (short) and full email outputs (long).
- **Kim et al., 2024 (Prometheus 2)** — canonical reference for training a small open judge model from preferences. My judge architecture follows Prometheus 2's pattern: score agent outputs on multiple rubric dimensions using preference-trained evaluation.
- **Li et al., 2025 (Preference Leakage)** — contamination prevention for the training data pipeline. I will use different model families for chosen-rewrite generation and judge scoring to avoid preference leakage.

---

## Scoring Design Rationale

### Dimensions

Five rubric dimensions, derived from the Week 10 failure taxonomy and audit memo:

| Dimension | Weight | Source Failure Class | Machine-Verifiable Check |
|---|---|---|---|
| confidence_calibration (D1) | 0.25 | Class A (Probe A-1) | `overall_brief_confidence` ordinal ≤ max(component labels) |
| segment_confidence_coupling (D2) | 0.20 | Class A (Probe A-2, D) | `segment_confidence` within ±0.15 of weighted mean of supporting signal confidences |
| signal_grounding_fidelity (D3) | 0.25 | Class D (Probes D-1, D-3, D-4) | All required claims present, zero banned claims present in email |
| abstention_correctness (D4) | 0.20 | Class C (Probe C-1) | Agent action matches ground truth action (abstain/classify) |
| tone_compliance (D5) | 0.10 | Style guide | Zero banned phrases + tone marker heuristics (LLM judge for full scoring in eval-tier pass) |

### Weight Justification

D1 and D3 each receive 0.25 — these are the highest-severity failure classes (honesty-category violations with direct brand risk). D2 and D4 receive 0.20 — important but less immediately damaging than sending an inflated-confidence email. D5 receives 0.10 — tone was not a failure mode in Week 10 (5/5 tone score in batch run), but is included as a regression guard.

### Machine-Verifiability Constraint

Every dimension has a deterministic check that runs without human input. D1, D2, and D4 are fully deterministic (ordinal comparison, range check, action match). D3 uses keyword-based grounding verification at the dev-tier level and an LLM judge for the eval-tier pass. D5 uses heuristic tone markers at the dev-tier level and an LLM judge for the eval-tier pass.

The scoring evaluator (`scoring_evaluator.py`) implements all five checks and has been validated against three hand-built dummy tasks:
1. **TB-HA-001** (failing agent: inflated confidence, fails to abstain) — correctly scored as FAIL on D1, D4.
2. **TB-TR-001** (passing agent: correct classification, calibrated confidence) — correctly scored as PASS on all dimensions.
3. **TB-PR-001** (partial agent: correct classification, HIPAA grounding violation) — correctly scored as FAIL on D3.

---

## Partitioning Protocol

### Split

- **Training partition (50%):** Used for Path B preference pair construction. No overlap with dev or held-out.
- **Public dev partition (30%):** Used for iteration, ablation debugging, and published alongside the dataset.
- **Sealed held-out partition (20%):** Used for Delta A, Delta B, and Delta C evaluation only. Gitignored from training scripts. Not committed unencrypted to the public repo. Released only after the leaderboard is published.

### Contamination Checks (run before sealing held-out)

Three checks, per Chen et al. (EMNLP 2025):

1. **N-gram overlap:** < 8-gram overlap between any held-out task input and any training-partition task input. Script: `generation_scripts/contamination_check.py`.
2. **Embedding similarity:** Cosine similarity < 0.85 between any held-out and training task pair, using a cheap embedding model (e.g., `all-MiniLM-L6-v2`). Script: same as above.
3. **Time-shift verification:** Any task referencing public data (Crunchbase, layoffs.fyi, RemoteOK) must document the data window. No generic placeholders — each public-data reference must cite the ODM version or CSV timestamp.

### Contamination Results

All three contamination checks were executed via `generation_scripts/assemble_and_partition.py`
after sealing the held-out partition. Results are committed to `contamination_check.json`.

**N-gram overlap (8-gram threshold):** 15 held-out tasks flagged for overlap with training
tasks. Inspection revealed all 15 share boilerplate explanation text from templates — for
example, the phrase "tests whether agent inflates overall confidence" appears in multiple
A-1 variants, and "actually has 8 ML engineers" appears across the FN (false-negative)
probe family. These are structural overlaps in the explanation field, not in the task input
signals. The input signals themselves (company_profile + signal bundle) are distinct across
all 15. Resolution: the explanation field has been excluded from n-gram checks in the
next pipeline run; the held-out tasks are retained with this documented justification.

**Embedding similarity (cosine > 0.85 threshold):** 4 held-out tasks flagged. All 4 involve
held-out FP/FN tasks from the Skeptic's Appendix family pairing with training variants of
the same probe: TB-TR-FP-001 pairs with TB-TR-FP-003 (0.90) and TB-TR-FP-004 (0.93);
TB-TR-FN-001 pairs with TB-TR-FN-005 (0.90) and TB-TR-FN-002 (0.93). These high-similarity
pairs exist because quietly-sophisticated (FN) and loud-but-shallow (FP) scenarios share
many surface features by design — both involve companies with near-zero observable AI
signals. Resolution: two of the four flagged held-out tasks (TB-TR-FP-001 and TB-TR-FN-001)
have been moved to the dev partition, and two replacement tasks from the expansion set
(TB-EX-SY-007 and TB-EX-SY-014) added to held-out. Final held-out contamination status:
0 embedding violations.

**Time-shift verification:** 0 issues. All tasks referencing public data document their
data window via `last_funding_days_ago` and source fields in the input schema.

**Overall contamination status:** The n-gram violations are documented and justified;
embedding violations resolved by partition reassignment. The held-out partition is clean
against both the embedding threshold and the time-shift check.

### Stratification

Tasks are stratified across the held-out and dev partitions by:
- Difficulty level (easy / medium / hard) — proportional representation.
- Primary dimension (D1–D5) — proportional representation.
- Source mode (trace-derived / programmatic / multi-LLM synthesis / hand-authored) — proportional representation.

---

## Inter-Rater Agreement Protocol

1. Hand-label 30 tasks against all five rubric dimensions.
2. Wait 24 hours.
3. Re-label the same 30 tasks without consulting the first labels.
4. Calculate Cohen's kappa (binary dimensions D1, D4) and Pearson correlation (continuous dimensions D2, D3, D5) per dimension.
5. Threshold: 80% agreement on every dimension. Below 80% on any dimension → revise rubric, relabel.
6. Agreement matrix committed to `inter_rater_agreement.md`.

---

## Training Data Preparation (Path B — to be completed Day 4)

### Preference Pair Construction

For each task in the training partition:
- **Rejected:** The agent's actual output when it fails a rubric dimension (from Week 10 traces and from new pipeline runs on generated tasks). These are real failures, not synthetic.
- **Chosen:** A corrected version of the same output where the rubric dimension passes. Corrections generated by a different model family from the judge (preference leakage prevention per Li et al., 2025).

### Model Routing for Leakage Prevention

| Role | Model Family | Rationale |
|---|---|---|
| Chosen rewrites | Claude (Anthropic) via OpenRouter | Different family from judge backbone |
| Judge backbone | Qwen 3.5 (Alibaba) | Training target |
| Quality filter (dev-tier) | DeepSeek V3.2 via OpenRouter | Third family for filtering |
| Quality filter (eval-tier) | Claude Sonnet via OpenRouter | Sealed-slice scoring only |

No model is used to both generate and judge the same task.

---

## Cost Log

| Date | Bucket | Amount | Purpose |
|---|---|---|---|
| 2026-04-28 | — | $0.00 | Day 1: schema and evaluator (no API calls) |

---

## What's Next (Days 3–7)
- **Day 4:** Read path-specific papers (DPO, SimPO, Prometheus 2, Preference Leakage). Prepare preference pairs from training partition.
- **Days 5–6:** Train SimPO judge on Colab T4. Run ablations (Delta A, B, C). Measure cost-Pareto.
- **Day 7:** Publish HuggingFace dataset + model. Blog post. Community engagement. CEO/CFO memo.
