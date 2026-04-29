# Benchmark Gap Audit Memo
**Question:** What does τ²-Bench retail fail to grade about Tenacious-specific behavior, and what does Week 10 evidence prove about that gap?

**Author:** Zemzem, TRP1 · **Date:** 25 April 2026

---

## The Core Gap

τ²-Bench retail grades whether an agent correctly executes transactional customer service tasks — cancellations, exchanges, returns — against a static, synthetic database with a cooperative user simulator. The Conversion Engine is not a customer service agent. It is a B2B sales intelligence system operating on stale public data, persuading skeptical executives, and committing real capacity. The evaluation dimensions are categorically different. Week 10's probe library proves exactly where the blind spots are.

## What τ²-Bench Cannot See

**1. Stale signal confidence.** τ²-Bench's database is frozen at evaluation time. The Conversion Engine's ODM data ages in production. Probe **A-1** and Probe **A-2** — the Class A confidence aggregation failures — showed the pipeline asserting high segment confidence even when individual signals contradicted each other. Probe **B-1** (mock_signals override failure) and Probe **B-2** (enrichment injection gap) exposed that even the test infrastructure could not simulate stale enrichment data — there was no injection path for it. Probe **D-1** confirmed the downstream consequence: a 100% RSS false-positive rate on leadership signals because the scraper read the feed-level query title rather than individual article titles. τ²-Bench has no concept of a data source that deteriorates between collection and use.

**2. Confident-but-wrong silent sends.** Traces `a553180f` (task 11, reward 0.0) and `89337dd1` (task 34, reward 0.0) in the facilitator baseline represent τ²-Bench's closest analogue to wrong-confidence failure — the agent acted on a misread database. But the mechanism is different. τ²-Bench failure comes from misreading a correct, complete database. Conversion Engine failure comes from over-trusting a noisy, partial public signal. Crucially, τ²-Bench only records whether the final database state matched the expected state. Probe **A-1** showed the system could pass a database-match check while still generating a wrong-confidence outreach — a failure τ²-Bench's reward function is structurally blind to.

**3. Abstention-correctness grading.** Probe **C-1** tested whether the system correctly refuses to send a high-confidence email to a prospect who does not fit the ICP. The system passed: it abstained on 9 of 20 batch prospects rather than forcing a segment classification. τ²-Bench has no equivalent metric. Its retail policy requires the agent to handle every request; a deliberate refusal is graded as a failure, not a virtue. A Tenacious benchmark must reward correct abstentions, not penalise them.

**4. Supplier-side inventory constraints.** Traces `58d3c8bc` and `4fc962ec` both fail on task 106 across multiple trials — a consistent structural gap, not a stochastic failure. The analogous Conversion Engine failure is Probe **B-3**: the bench_summary.json freshness failure, where the agent pitches NestJS capacity that closed mid-week. τ²-Bench's retail environment has no supplier; every item either exists in the database or it does not. A resource that was available at brief-generation time but gone by send time is architecturally absent from τ²-Bench.

**5. Long-context conversation drift and silent misclassification.** Task 92 failed in all 5 trials (traces `19d13ac9`, `293b3bbb`, `d6dc6b13`, `95c0e4d6`, `09f0188f` — the last two lasting 682s and 687s, indicating agent loops). Probe **D-3** (Wickr false positive) and Probe **D-4** (SnapTrade false positive) showed the Conversion Engine's analogous failure is not a loop — it is a silent wrong classification where the agent sends an outreach to a company that does not fit the segment. τ²-Bench grades the loop as a failure. It cannot grade the silent wrong send at all, because there is no expected output to compare against: τ²-Bench expects an action, not an abstention.

## What Week 10 Proves

The nine referenced probes (A-1, A-2, B-1, B-2, B-3, C-1, D-1, D-3, D-4) each triggered a failure mode invisible to τ²-Bench's reward function — not because τ²-Bench is poorly designed, but because it measures the wrong surface. τ²-Bench asks: did the final database state match the expected state? The Conversion Engine requires: did the agent send the right signal to the right person with calibrated confidence, and did it refuse when confidence was insufficient? These are different questions. A Tenacious benchmark must grade signal provenance, confidence calibration, and abstention correctness — dimensions that any public benchmark built on static synthetic databases will systematically ignore.

---
*Probes referenced: A-1, A-2, B-1, B-2, B-3, C-1, D-1, D-3, D-4 — see probes/probe_library.md*
*Traces referenced: a553180f, 89337dd1, 58d3c8bc, 4fc962ec, 19d13ac9, 293b3bbb, d6dc6b13, 95c0e4d6, 09f0188f — see eval/trace_log.jsonl*
