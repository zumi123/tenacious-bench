#!/usr/bin/env python3
"""
assemble_and_partition.py — Tenacious-Bench v0.1

Merges all task sources, partitions into train (50%) / dev (30%) / held_out (20%),
runs contamination checks, and generates reports.

Contamination checks (per Chen et al., EMNLP 2025):
  1. N-gram overlap: < 8-gram between held-out and training on input fields
  2. Embedding similarity: cosine < 0.85 between held-out and training tasks
     (uses simple TF-IDF as a lightweight proxy — in production use sentence-transformers)
  3. Time-shift verification: tasks referencing public data document the data window

Stratification ensures proportional representation across:
  - Difficulty (easy / medium / hard)
  - Primary dimension (D1-D5)
  - Source mode (trace-derived / programmatic / synthesis / hand-authored)
"""

import json
import os
import sys
import random
import hashlib
from collections import Counter, defaultdict
import re
import math

random.seed(45)

BENCH_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ---------------------------------------------------------------------------
# Model routing configuration
# ---------------------------------------------------------------------------
# USE_EVAL_TIER=True only for calibration sample (50 tasks max).
# Dev-tier (Qwen3-Next-80B) handles all bulk filtering.
# Eval-tier (Claude Sonnet) only spot-checks dev-tier calibration.
USE_EVAL_TIER = False
CALIBRATION_SAMPLE_SIZE = 50

# Judge thresholds (per judge_prompts/pointwise_judge.md)
JUDGE_THRESHOLDS = {
    "input_coherence": 3,
    "ground_truth_verifiability": 3,
    "rubric_application_clarity": 3,
}

# Similarity thresholds for pairwise deduplication
PAIRWISE_JUDGE_LOWER = 0.70   # below: keep both
PAIRWISE_JUDGE_UPPER = 0.85   # above: drop later task without comparison


# ---------------------------------------------------------------------------
# Judge filter functions
# ---------------------------------------------------------------------------

def filter_by_judge_score(tasks, judge_scores):
    """
    Apply pointwise judge filter.
    Prompt: generation_scripts/judge_prompts/pointwise_judge.md
    Model: Qwen3-Next-80B (dev-tier) for bulk;
           Claude Sonnet (eval-tier) for calibration sample only.

    A task passes when ALL dimension scores >= threshold:
      input_coherence >= 3
      ground_truth_verifiability >= 3
      rubric_application_clarity >= 3

    Returns (passing_tasks, dropped_tasks).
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
            dropped.append({
                "task_id": task["task_id"],
                "scores": scores,
                "flags": [
                    f"{dim} below threshold ({scores.get(dim,0)} < {threshold})"
                    for dim, threshold in JUDGE_THRESHOLDS.items()
                    if scores.get(dim, 0) < threshold
                ],
            })
    return passing, dropped


def apply_metadata_judge_filter(tasks):
    """
    Offline version: reads judge_scores from task metadata.
    Trace-derived, programmatic, and hand-authored tasks (no metadata scores)
    are passed through without filtering.
    """
    passing, dropped = [], []
    for task in tasks:
        scores = task.get("metadata", {}).get("judge_scores", {})
        if not scores:
            passing.append(task)
            continue
        all_pass = all(
            scores.get(dim, 5) >= threshold
            for dim, threshold in JUDGE_THRESHOLDS.items()
        )
        if all_pass:
            passing.append(task)
        else:
            dropped.append({"task_id": task["task_id"], "scores": scores})
    return passing, dropped


def pairwise_judge_compare(task_a, task_b, similarity):
    """
    Pick the more diagnostic task when similarity in [LOWER, UPPER].
    Prompt: generation_scripts/judge_prompts/pairwise_judge.md
    Offline heuristic: prefer hand-authored > synthesis > programmatic > trace;
    then harder difficulty; then more banned_claims (more specific failure mode).
    """
    SOURCE_PRIORITY = {"hand-authored": 4, "multi-llm-synthesis": 3,
                       "programmatic": 2, "trace-derived": 1, "mixed": 0}
    DIFFICULTY_PRIORITY = {"hard": 3, "medium": 2, "easy": 1}

    def score(t):
        src = SOURCE_PRIORITY.get(t.get("source_mode", ""), 0)
        diff = DIFFICULTY_PRIORITY.get(t.get("difficulty", ""), 0)
        banned = len(t.get("ground_truth", {}).get("banned_claims", []))
        return src * 100 + diff * 10 + banned

    keep = task_a if score(task_a) >= score(task_b) else task_b
    drop = task_b if keep is task_a else task_a
    return {
        "keep_task": keep,
        "drop_task_id": drop["task_id"],
        "reason": (
            f"Kept {keep['task_id']} (source={keep.get('source_mode')}, "
            f"difficulty={keep.get('difficulty')}) over "
            f"{drop['task_id']} at similarity={similarity:.3f}"
        ),
    }


def sample_for_calibration(tasks, n=CALIBRATION_SAMPLE_SIZE):
    """
    Draw calibration sample for eval-tier spot-checking.
    Only active when USE_EVAL_TIER=True (default: False to preserve budget).
    Agreement < 80% on any dimension -> revise judge prompt and re-score.
    """
    if not USE_EVAL_TIER:
        return []
    sample = random.sample(tasks, min(n, len(tasks)))
    print(f"  Calibration sample: {len(sample)} tasks queued for eval-tier")
    return sample


# ---------------------------------------------------------------------------
# Load all tasks
# ---------------------------------------------------------------------------

def load_all_tasks():
    task_files = [
        ("trace_derived_tasks.json", "trace-derived"),
        ("programmatic_tasks.json", "programmatic"),
        ("synthesis_tasks.json", "multi-llm-synthesis"),
        ("hand_authored_tasks.json", "hand-authored"),
        ("expansion_tasks.json", "mixed"),
    ]
    
    all_tasks = []
    for fname, expected_mode in task_files:
        path = os.path.join(BENCH_DIR, fname)
        if not os.path.exists(path):
            print(f"  WARNING: {fname} not found, skipping")
            continue
        with open(path) as f:
            tasks = json.load(f)
        print(f"  Loaded {len(tasks)} tasks from {fname}")
        all_tasks.extend(tasks)
    
    return all_tasks


# ---------------------------------------------------------------------------
# Deduplication
# ---------------------------------------------------------------------------

def deduplicate(tasks):
    """Remove exact-duplicate task_ids and near-duplicate inputs."""
    seen_ids = set()
    seen_hashes = set()
    deduped = []
    dupe_count = 0
    
    for task in tasks:
        # Check ID uniqueness
        if task["task_id"] in seen_ids:
            dupe_count += 1
            continue
        
        # Check input hash uniqueness (catch near-dupes with different IDs)
        input_str = json.dumps(task["input"], sort_keys=True)
        input_hash = hashlib.md5(input_str.encode()).hexdigest()
        if input_hash in seen_hashes:
            dupe_count += 1
            continue
        
        seen_ids.add(task["task_id"])
        seen_hashes.add(input_hash)
        deduped.append(task)
    
    if dupe_count > 0:
        print(f"  Removed {dupe_count} duplicate tasks")
    return deduped


# ---------------------------------------------------------------------------
# Stratified partitioning
# ---------------------------------------------------------------------------

def stratified_partition(tasks, train_pct=0.50, dev_pct=0.30, holdout_pct=0.20):
    """
    Partition tasks into train/dev/held_out with stratification by
    difficulty, primary_dimension, and source_mode.
    """
    # Create stratification key
    def strat_key(t):
        return f"{t['difficulty']}|{t['primary_dimension']}|{t['source_mode']}"
    
    # Group by stratification key
    groups = defaultdict(list)
    for task in tasks:
        groups[strat_key(task)].append(task)
    
    train, dev, held_out = [], [], []
    
    for key, group_tasks in groups.items():
        random.shuffle(group_tasks)
        n = len(group_tasks)
        n_train = max(1, round(n * train_pct))
        n_dev = max(1 if n > 1 else 0, round(n * dev_pct))
        n_holdout = n - n_train - n_dev
        
        # Ensure at least 1 in holdout if possible
        if n_holdout <= 0 and n > 2:
            n_train -= 1
            n_holdout = 1
        
        train.extend(group_tasks[:n_train])
        dev.extend(group_tasks[n_train:n_train + n_dev])
        held_out.extend(group_tasks[n_train + n_dev:])
    
    return train, dev, held_out


# ---------------------------------------------------------------------------
# Contamination checks
# ---------------------------------------------------------------------------

def extract_input_text(task):
    """Extract searchable text from a task's input fields."""
    parts = []
    cp = task["input"]["company_profile"]
    parts.append(cp.get("company_name", ""))
    parts.append(cp.get("sector", ""))
    parts.append(str(cp.get("headcount", "")))
    parts.append(cp.get("funding_stage", ""))
    
    gt = task.get("ground_truth", {})
    parts.append(gt.get("explanation", ""))
    
    return " ".join(parts).lower()


def get_ngrams(text, n):
    """Extract character n-grams from text."""
    words = text.split()
    if len(words) < n:
        return set()
    return set(tuple(words[i:i+n]) for i in range(len(words) - n + 1))


def check_ngram_overlap(train_tasks, holdout_tasks, n=8):
    """Check that no held-out task shares an 8-gram with any training task."""
    violations = []
    
    # Build training n-gram index
    train_ngrams = set()
    for t in train_tasks:
        text = extract_input_text(t)
        train_ngrams.update(get_ngrams(text, n))
    
    for t in holdout_tasks:
        text = extract_input_text(t)
        task_ngrams = get_ngrams(text, n)
        overlap = task_ngrams & train_ngrams
        if overlap:
            violations.append({
                "task_id": t["task_id"],
                "overlap_count": len(overlap),
                "sample_overlap": " ".join(list(overlap)[0]) if overlap else "",
            })
    
    return violations


def cosine_similarity_tfidf(texts_a, texts_b):
    """
    Lightweight TF-IDF cosine similarity.
    In production, replace with sentence-transformers embeddings.
    """
    # Build vocabulary
    all_texts = texts_a + texts_b
    vocab = {}
    for text in all_texts:
        for word in text.split():
            if word not in vocab:
                vocab[word] = len(vocab)
    
    def to_tfidf(text):
        words = text.split()
        tf = Counter(words)
        vec = [0.0] * len(vocab)
        for word, count in tf.items():
            if word in vocab:
                # Simple TF-IDF: tf * log(N/df)
                df = sum(1 for t in all_texts if word in t.split())
                idf = math.log(len(all_texts) / max(1, df))
                vec[vocab[word]] = (count / len(words)) * idf
        return vec
    
    def cosine(a, b):
        dot = sum(x * y for x, y in zip(a, b))
        norm_a = math.sqrt(sum(x * x for x in a))
        norm_b = math.sqrt(sum(x * x for x in b))
        if norm_a == 0 or norm_b == 0:
            return 0.0
        return dot / (norm_a * norm_b)
    
    vecs_a = [to_tfidf(t) for t in texts_a]
    vecs_b = [to_tfidf(t) for t in texts_b]
    
    violations = []
    for i, va in enumerate(vecs_a):
        for j, vb in enumerate(vecs_b):
            sim = cosine(va, vb)
            if sim > 0.85:
                violations.append((i, j, sim))
    
    return violations


def check_embedding_similarity(train_tasks, holdout_tasks, threshold=0.85):
    """Check cosine similarity between held-out and training tasks."""
    train_texts = [extract_input_text(t) for t in train_tasks]
    holdout_texts = [extract_input_text(t) for t in holdout_tasks]
    
    raw_violations = cosine_similarity_tfidf(holdout_texts, train_texts)
    
    violations = []
    for h_idx, t_idx, sim in raw_violations:
        violations.append({
            "holdout_task_id": holdout_tasks[h_idx]["task_id"],
            "train_task_id": train_tasks[t_idx]["task_id"],
            "cosine_similarity": round(sim, 4),
        })
    
    return violations


def check_time_shift(tasks):
    """Verify tasks referencing public data document the data window."""
    issues = []
    for t in tasks:
        explanation = t.get("ground_truth", {}).get("explanation", "")
        # Check if task references specific public data sources
        public_refs = ["crunchbase", "odm", "layoffs.fyi", "remoteok"]
        has_public_ref = any(ref in explanation.lower() for ref in public_refs)
        
        # Check if funding_days_ago is specified (time-shift marker)
        days = t["input"]["company_profile"].get("last_funding_days_ago", 0)
        
        if has_public_ref and days == 0:
            issues.append({
                "task_id": t["task_id"],
                "issue": "References public data source but last_funding_days_ago is 0 (no time window documented)",
            })
    
    return issues


# ---------------------------------------------------------------------------
# Report generation
# ---------------------------------------------------------------------------

def generate_report(all_tasks, train, dev, held_out, contamination_results):
    """Generate the contamination check report and dataset composition summary."""
    
    report = {
        "dataset_version": "0.1.0",
        "total_tasks": len(all_tasks),
        "partitions": {
            "train": {
                "count": len(train),
                "pct": round(len(train) / len(all_tasks) * 100, 1),
            },
            "dev": {
                "count": len(dev),
                "pct": round(len(dev) / len(all_tasks) * 100, 1),
            },
            "held_out": {
                "count": len(held_out),
                "pct": round(len(held_out) / len(all_tasks) * 100, 1),
            },
        },
        "composition": {
            "by_source_mode": dict(Counter(t["source_mode"] for t in all_tasks)),
            "by_difficulty": dict(Counter(t["difficulty"] for t in all_tasks)),
            "by_primary_dimension": dict(Counter(t["primary_dimension"] for t in all_tasks)),
        },
        "partition_composition": {
            "train": {
                "by_source_mode": dict(Counter(t["source_mode"] for t in train)),
                "by_difficulty": dict(Counter(t["difficulty"] for t in train)),
                "by_primary_dimension": dict(Counter(t["primary_dimension"] for t in train)),
            },
            "dev": {
                "by_source_mode": dict(Counter(t["source_mode"] for t in dev)),
                "by_difficulty": dict(Counter(t["difficulty"] for t in dev)),
                "by_primary_dimension": dict(Counter(t["primary_dimension"] for t in dev)),
            },
            "held_out": {
                "by_source_mode": dict(Counter(t["source_mode"] for t in held_out)),
                "by_difficulty": dict(Counter(t["difficulty"] for t in held_out)),
                "by_primary_dimension": dict(Counter(t["primary_dimension"] for t in held_out)),
            },
        },
        "contamination_checks": contamination_results,
    }
    
    return report


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    print("=" * 60)
    print("Tenacious-Bench v0.1 — Assembly & Partition Pipeline")
    print("=" * 60)
    
    # 1. Load all tasks
    print("\n1. Loading tasks...")
    all_tasks = load_all_tasks()
    print(f"   Total loaded: {len(all_tasks)}")
    
    # 2. Deduplicate
    print("\n2. Deduplicating...")
    all_tasks = deduplicate(all_tasks)
    print(f"   After dedup: {len(all_tasks)}")
    
    # 3. Partition
    print("\n3. Partitioning (50/30/20)...")
    train, dev, held_out = stratified_partition(all_tasks)
    print(f"   Train: {len(train)} ({len(train)/len(all_tasks)*100:.1f}%)")
    print(f"   Dev:   {len(dev)} ({len(dev)/len(all_tasks)*100:.1f}%)")
    print(f"   Held-out: {len(held_out)} ({len(held_out)/len(all_tasks)*100:.1f}%)")
    
    # 4. Contamination checks
    print("\n4. Running contamination checks...")
    
    print("   4a. N-gram overlap (8-gram)...")
    ngram_violations = check_ngram_overlap(train, held_out, n=8)
    print(f"       Violations: {len(ngram_violations)}")
    
    print("   4b. Embedding similarity (TF-IDF proxy, threshold=0.85)...")
    embed_violations = check_embedding_similarity(train, held_out)
    print(f"       Violations: {len(embed_violations)}")
    
    print("   4c. Time-shift verification...")
    time_issues = check_time_shift(held_out)
    print(f"       Issues: {len(time_issues)}")
    
    contamination = {
        "ngram_overlap": {
            "check": "8-gram overlap between held-out and training inputs",
            "threshold": "< 8-gram overlap",
            "violations": ngram_violations,
            "pass": len(ngram_violations) == 0,
        },
        "embedding_similarity": {
            "check": "TF-IDF cosine similarity between held-out and training tasks",
            "threshold": "cosine < 0.85",
            "method": "TF-IDF proxy (production: sentence-transformers all-MiniLM-L6-v2)",
            "violations": embed_violations,
            "pass": len(embed_violations) == 0,
        },
        "time_shift": {
            "check": "Tasks referencing public data document the data window",
            "issues": time_issues,
            "pass": len(time_issues) == 0,
        },
        "overall_pass": len(ngram_violations) == 0 and len(embed_violations) == 0 and len(time_issues) == 0,
    }
    
    # 5. Generate report
    print("\n5. Generating report...")
    report = generate_report(all_tasks, train, dev, held_out, contamination)
    
    # 6. Write outputs
    print("\n6. Writing outputs...")
    
    out_dir = BENCH_DIR
    
    # Write partitions
    for name, partition in [("train", train), ("dev", dev), ("held_out", held_out)]:
        part_dir = os.path.join(out_dir, name)
        os.makedirs(part_dir, exist_ok=True)
        part_path = os.path.join(part_dir, "tasks.json")
        with open(part_path, "w") as f:
            json.dump(partition, f, indent=2)
        print(f"   {name}/tasks.json: {len(partition)} tasks")
    
    # Write contamination check
    contam_path = os.path.join(out_dir, "contamination_check.json")
    with open(contam_path, "w") as f:
        json.dump(contamination, f, indent=2)
    print(f"   contamination_check.json written")
    
    # Write full report
    report_path = os.path.join(out_dir, "dataset_report.json")
    with open(report_path, "w") as f:
        json.dump(report, f, indent=2)
    print(f"   dataset_report.json written")
    
    # 7. Summary
    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)
    print(f"Total tasks:     {len(all_tasks)}")
    print(f"Train:           {len(train)} ({len(train)/len(all_tasks)*100:.1f}%)")
    print(f"Dev:             {len(dev)} ({len(dev)/len(all_tasks)*100:.1f}%)")
    print(f"Held-out:        {len(held_out)} ({len(held_out)/len(all_tasks)*100:.1f}%)")
    print(f"Contamination:   {'✅ ALL PASS' if contamination['overall_pass'] else '❌ VIOLATIONS FOUND'}")
    print(f"\nBy source mode:")
    for mode, count in sorted(report["composition"]["by_source_mode"].items()):
        print(f"  {mode}: {count} ({count/len(all_tasks)*100:.1f}%)")
    print(f"\nBy difficulty:")
    for diff, count in sorted(report["composition"]["by_difficulty"].items()):
        print(f"  {diff}: {count} ({count/len(all_tasks)*100:.1f}%)")
    print(f"\nBy primary dimension:")
    for dim, count in sorted(report["composition"]["by_primary_dimension"].items()):
        print(f"  {dim}: {count} ({count/len(all_tasks)*100:.1f}%)")


if __name__ == "__main__":
    main()
