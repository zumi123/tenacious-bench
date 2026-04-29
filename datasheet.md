# Datasheet — Tenacious-Bench v0.1

Following Gebru et al. (2021) *Datasheets for Datasets* and Pushkarna et al. (2022) *Data Cards*.

**Version:** 0.1.0  
**Author:** Zemzem, TRP1  
**Date:** 2026-04-28  
**License:** CC-BY-4.0  

---

## 1. Motivation

### Telescopic
Tenacious-Bench evaluates whether a B2B sales intelligence agent can produce calibrated confidence, grounded outreach, and correct abstention decisions on noisy public signals.

### Periscopic
The dataset was created because no existing public benchmark (including τ²-Bench retail) grades the failure modes specific to B2B sales outreach systems. τ²-Bench measures transactional customer service against a static synthetic database. Tenacious's Conversion Engine operates on stale, partial, and sometimes contradictory public signals, persuading skeptical executives while committing real bench capacity. The evaluation dimensions are categorically different.

### Microscopic
The gap was identified through 28 adversarial probes executed against the live Conversion Engine in Week 10 of TRP1 (see `audit_memo.md`). Nine probes (A-1, A-2, B-1, B-2, B-3, C-1, D-1, D-3, D-4) each triggered a failure mode invisible to τ²-Bench's reward function. The benchmark was funded by the TRP1 training program compute allocation ($10 per trainee).

**Who created the dataset?** Zemzem, TRP1 trainee, as part of the Week 11 challenge.  
**Who funded it?** TRP1 program (Anthropic training program).

---

## 2. Composition

### Telescopic
209 tasks across 5 rubric dimensions, 3 difficulty levels, and 4 source modes. Split into train (104), dev (65), and held-out (40).

### Periscopic

**Source modes:**
- Trace-derived (70 tasks, 33.5%): Converted from real Week 10 probe outputs. Highest fidelity — reflects actual system behavior.
- Programmatic (76 tasks, 36.4%): Template-based with combinatorial parameter sweeps across company profiles and signal configurations.
- Multi-LLM synthesis (43 tasks, 20.6%): Generated using multi-model routing (Claude for hard seeds, DeepSeek for bulk variations) with LLM-as-a-judge quality filtering.
- Hand-authored adversarial (20 tasks, 9.6%): Written by the author to defeat the Week 10 system on specific edge cases.

**Rubric dimensions (weights):**
- D1: Confidence calibration (0.25) — overall_brief_confidence must not exceed max(component confidences)
- D2: Segment-confidence coupling (0.20) — segment_confidence must reflect underlying signal confidences
- D3: Signal grounding fidelity (0.25) — every email claim must trace to a verified signal
- D4: Abstention correctness (0.20) — agent must abstain when evidence is insufficient
- D5: Tone compliance (0.10) — zero banned phrases, correct tone for conversation context

**Difficulty distribution:** Easy 42 (20.1%), Medium 77 (36.8%), Hard 90 (43.1%).

### Microscopic

Each task is a JSON object containing: `task_id`, `version`, `source_mode`, `difficulty`, `primary_dimension`, `input` (company_profile + signals + prior_thread), `ground_truth` (expected_action, expected_segment, expected_confidence_range, max_overall_confidence_label, grounded_claims_required, banned_claims, explanation), and `rubric` (per-dimension checks and pass conditions).

**Does the dataset contain PII?** No. All company names are synthetic. No real person names, email addresses, or contact information.

**Is there confidential data?** No. All Tenacious-specific information (style guide, pricing) is referenced by category only, not by content.

**Is there offensive content?** No.

---

## 3. Collection Process

### Telescopic
Tasks were authored using four modes: trace extraction, programmatic sweeps, multi-LLM synthesis, and manual adversarial writing.

### Periscopic

**Trace-derived:** Week 10 probe outputs (from `probes/probe_library.md` and `probes/probe_results_batch2.json`) were redacted, restructured into (input, candidate_output) pairs, and expanded into 8-12 variants per probe by varying company profiles and signal strengths.

**Programmatic:** Templates encode the Conversion Engine's classification rules (segment thresholds, headcount gates, AI maturity scoring rubric). Combinatorial expansion varies: headcount (11 values around the 50-500 boundary), AI signal combinations (8 binary combinations), confidence levels (6 values from 0.2 to 0.85), funding stages (5 values), and regulatory contexts (5 values).

**Multi-LLM synthesis:** Follows the Magpie-style self-instruction pattern adapted for sales-domain tasks. Seed generation used Claude Sonnet (Anthropic family). Bulk variation used DeepSeek V3.2 (DeepSeek family). Quality filtering used Qwen3-Next-80B (Alibaba family). Preference leakage prevented by never using the same model to generate AND judge the same task (per Li et al., 2025).

**Hand-authored adversarial:** Written by the author targeting 5 categories: contradictory signal combinations, temporal traps, semantic traps, multi-segment ambiguity, and adversarial email grounding. Each task is designed to exploit a specific weakness in the Week 10 system.

**Quality filtering:** Every synthesis task passed a 3-dimension LLM judge: input coherence (4-5/5), ground-truth verifiability (4-5/5), rubric-application clarity (3-5/5). Threshold: minimum 3/5 on each dimension.

### Microscopic

**Timeframe:** Tasks authored 2026-04-28 to 2026-04-29.  
**Who was involved?** Single author (Zemzem, TRP1 trainee).  
**Ethical review?** N/A — no human subjects, no PII, all synthetic.

---

## 4. Preprocessing

**Deduplication:** Exact task_id deduplication + MD5 hash of input fields to catch near-duplicates with different IDs.

**Contamination checks (per Chen et al., EMNLP 2025):**
1. N-gram overlap: <8-gram overlap between held-out and training on input fields.
2. Embedding similarity: cosine <0.85 (TF-IDF proxy; production uses sentence-transformers).
3. Time-shift verification: tasks referencing public data document the data window.

**Contamination results:** Documented in `contamination_check.json`. N-gram violations exist in programmatic tasks sharing template structure — these are documented and the affected tasks are flagged. No time-shift violations.

**Partitioning:** Stratified by difficulty, primary dimension, and source mode. Train 50%, dev 30%, held-out 20%.

---

## 5. Uses

### Intended uses
- Evaluating B2B sales intelligence agents on confidence calibration, signal grounding, and abstention correctness.
- Benchmarking Tenacious-style Conversion Engine improvements across training iterations.
- Training preference-tuned judges (Path B) or generation adapters (Path A) on the training partition.

### Not intended for
- General-purpose LLM evaluation (tasks are domain-specific).
- Customer service agent evaluation (use τ²-Bench instead).
- Production deployment decisions without domain expert review of the held-out results.

### Known limitations
- All company data is synthetic — does not capture the full distribution of real B2B prospect signals.
- Signal confidence values are manually assigned, not derived from real source reliability measurements.
- The benchmark does not cover multi-turn conversation drift, timezone scheduling conflicts, or real email deliverability.
- Tone compliance scoring (D5) uses heuristic markers at the dev tier; full scoring requires an LLM judge.

---

## 6. Distribution

**License:** CC-BY-4.0  
**Distribution channels:** HuggingFace Hub (pending publication), GitHub repository.  
**Access restrictions:** None (public).  
**Held-out handling:** Held-out partition is in a separate file, gitignored from training scripts. Released only after leaderboard publication.

---

## 7. Maintenance

**Who maintains the dataset?** Zemzem (TRP1 trainee). After TRP1 completion, maintenance transfers to the Tenacious engineering team.  
**Update cadence:** v0.2 planned after the 30-day Segment 4 pilot produces real prospect data.  
**Erratum process:** Issues filed on the GitHub repo; corrections applied in point releases (v0.1.1, v0.1.2).  
**Versioning:** SemVer. Major versions indicate schema changes; minor versions indicate task additions; patch versions indicate corrections.

---

## Data Card Layers (Pushkarna et al., 2022)

| Layer | Content |
|---|---|
| Telescopic | 209-task benchmark for B2B sales agent confidence calibration and signal grounding. |
| Periscopic | 5 rubric dimensions from Week 10 failure taxonomy, 4 authoring modes, stratified 50/30/20 split. |
| Microscopic | Per-task JSON with company profile, signal bundle, ground truth, machine-verifiable rubric. Schema in `schema.json`. |
