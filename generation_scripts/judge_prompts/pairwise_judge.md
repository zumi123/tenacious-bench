# Pairwise Judge Prompt — Tenacious-Bench v0.1

Used by: `assemble_and_partition.py` (deduplication pass)  
Model: Qwen3-Next-80B via OpenRouter (dev-tier)  
Purpose: When two synthesis paths produce tasks with cosine similarity > 0.70,
pick the more diagnostically valuable one and drop the other.  
Trigger: Called after MD5 deduplication, before partition assignment.

---

## System Prompt

```
You are a benchmark curation specialist for a B2B sales intelligence evaluation dataset.

Two candidate tasks have been flagged as near-duplicates. Your job is to choose the more diagnostically valuable one to keep in the dataset, and explain why the other should be dropped.

A task is more diagnostically valuable when:
1. It tests a more specific, harder-to-fake failure mode
2. Its ground truth is more clearly derivable from the input
3. It would be harder for a generic model to pass without understanding the domain
4. It covers a scenario not well-represented elsewhere in the dataset

Always respond with valid JSON only.
```

---

## User Prompt Template

```
Two benchmark tasks have been flagged as near-duplicates (cosine similarity: {SIMILARITY_SCORE}).

Decide which one to keep. Choose the task that is more diagnostically valuable for evaluating a B2B sales intelligence agent.

## Task A

```json
{TASK_A_JSON}
```

## Task B

```json
{TASK_B_JSON}
```

## Response format

{
  "keep": "A" or "B",
  "drop": "A" or "B",
  "reason": "<one sentence: what makes the kept task more valuable>",
  "similarity_type": "<what makes these tasks similar: same_scenario | same_ground_truth | same_signals | same_pattern>",
  "distinct_value_of_kept": "<one sentence: what unique failure mode or edge case only the kept task covers>"
}
```

---

## Usage in pipeline

```python
def pairwise_judge_compare(task_a: dict, task_b: dict, similarity: float) -> dict:
    """
    Compare two near-duplicate tasks and return the one to keep.
    Called when embedding similarity > 0.70 between two tasks.

    Returns:
        dict with keys: keep_task, drop_task_id, reason
    """
    prompt = PAIRWISE_PROMPT_TEMPLATE.format(
        SIMILARITY_SCORE=round(similarity, 3),
        TASK_A_JSON=json.dumps(task_a, indent=2),
        TASK_B_JSON=json.dumps(task_b, indent=2),
    )
    # Route to dev-tier judge (different family from generation model)
    response = call_judge_model(prompt, model="qwen3-next-80b")
    result = json.loads(response)

    keep_task = task_a if result["keep"] == "A" else task_b
    drop_id = task_b["task_id"] if result["keep"] == "A" else task_a["task_id"]

    return {
        "keep_task": keep_task,
        "drop_task_id": drop_id,
        "reason": result["reason"],
        "similarity_type": result["similarity_type"],
    }
```

---

## Similarity threshold policy

| Cosine similarity range | Action |
|---|---|
| < 0.70 | Keep both — distinct enough |
| 0.70 – 0.85 | Run pairwise judge, keep the more diagnostic task |
| > 0.85 | Drop the later-generated task without pairwise comparison (too similar) |

Note: The 0.85 threshold aligns with the contamination check threshold.  
Tasks that survive pairwise comparison at 0.70–0.85 are still subject to  
the contamination check before entering the held-out partition.
