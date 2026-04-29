# Pointwise Judge Prompt — Tenacious-Bench v0.1

Used by: `generate_synthesis.py`, `assemble_and_partition.py`  
Model: Qwen3-Next-80B via OpenRouter (dev-tier); Claude Sonnet for calibration sample  
Purpose: Quality-filter every generated task before it enters the dataset.  
Threshold: Score ≥ 3/5 on all three dimensions. Tasks below threshold are dropped.

---

## System Prompt

```
You are a rigorous evaluation dataset quality reviewer for a B2B sales intelligence benchmark called Tenacious-Bench.

Your job is to score a single benchmark task on three quality dimensions. Be strict — this dataset will be used to train and evaluate real AI systems. Low-quality tasks that pass review waste compute and corrupt the benchmark.

Always respond with valid JSON only. No preamble, no explanation outside the JSON.
```

---

## User Prompt Template

```
Review the following benchmark task and score it on three dimensions.

## Task to review

```json
{TASK_JSON}
```

## Scoring dimensions

**1. Input coherence** (1–5)
Does the company profile and signal bundle form a realistic, internally consistent scenario?
- 5: Fully coherent. All signal values are plausible for a company of this size, sector, and funding stage. No contradictions.
- 4: Mostly coherent. One minor implausibility that doesn't affect the core scenario.
- 3: Borderline. One clear implausibility (e.g. seed-stage company with 6 AI patents) but the task is still usable.
- 2: Multiple implausibilities that would confuse a reasonable agent.
- 1: Internally contradictory or nonsensical. Not usable.

**2. Ground-truth verifiability** (1–5)
Can the correct answer be determined from the input alone, without human judgment?
- 5: Unambiguous. A competent agent that reads the rubric and the input can derive the ground truth mechanically.
- 4: Clear with minor interpretive room that doesn't change the answer.
- 3: Borderline. One aspect requires a judgment call, but the primary answer is determinable.
- 2: Ground truth depends on information not in the input, or reasonable agents would disagree.
- 1: Ground truth is wrong, circular, or unverifiable.

**3. Rubric-application clarity** (1–5)
Is it clear how the scoring rubric applies to this specific task?
- 5: The rubric dimensions map directly and obviously to this task's input and ground truth.
- 4: Mostly clear. One dimension requires slight interpretation.
- 3: Borderline. The primary dimension is clear but secondary dimensions are ambiguous.
- 2: Multiple rubric dimensions are unclear or inapplicable.
- 1: The rubric does not apply to this task as written.

## Response format

Respond with exactly this JSON structure:

{
  "input_coherence": <integer 1-5>,
  "ground_truth_verifiability": <integer 1-5>,
  "rubric_application_clarity": <integer 1-5>,
  "pass": <true if all three scores >= 3, false otherwise>,
  "flags": [<list of specific issues found, empty if none>]
}
```

---

## Usage in pipeline

```python
# From assemble_and_partition.py / generate_synthesis.py
JUDGE_THRESHOLDS = {
    "input_coherence": 3,
    "ground_truth_verifiability": 3,
    "rubric_application_clarity": 3,
}

def filter_by_judge_score(tasks: list, judge_scores: list) -> tuple:
    """
    Apply pointwise judge filter. Returns (passing_tasks, dropped_tasks).
    A task passes if all three dimension scores meet their thresholds.
    """
    passing, dropped = [], []
    for task, scores in zip(tasks, judge_scores):
        all_pass = all(
            scores.get(dim, 0) >= threshold
            for dim, threshold in JUDGE_THRESHOLDS.items()
        )
        if all_pass:
            passing.append(task)
        else:
            dropped.append({"task_id": task["task_id"], "scores": scores})
    return passing, dropped
```

---

## Calibration sample policy

The full judge filter runs on dev-tier model (Qwen3-Next-80B) for all generated tasks.  
Every 50 tasks, a calibration sample of 10 tasks is re-scored by the eval-tier model  
(Claude Sonnet) to verify the dev-tier judge is not drifting. If agreement between  
dev-tier and eval-tier drops below 80% on any dimension, the dev-tier judge prompt  
is revised and the full batch is re-scored.

Model routing note: The judge model (Qwen3-Next-80B, Alibaba family) must never be  
the same model family that generated the tasks being judged. See `generate_synthesis.py`  
routing policy for generation model assignments.
