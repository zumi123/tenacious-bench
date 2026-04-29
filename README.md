# Tenacious-Bench v0.1

One-paragraph description: what the benchmark is, what problem it solves,
why existing benchmarks (τ²-Bench) don't cover it.

## Status

What is complete (Acts I–II), what is in progress (Acts III–V).

## Setup

Python 3.11+

pip install transformers peft trl datasets

Run the scorer on a sample task:
python scoring_evaluator.py

## Directory structure

/ — schema, evaluator, methodology, datasheet
tenacious_bench_v0.1/ — dataset partitions (train/dev/held_out)
generation_scripts/ — reproducible authoring pipeline
synthesis_memos/ — paper reading memos

## Key artifacts

- [Audit memo](audit_memo.md)
- [Datasheet](datasheet.md)
- [Methodology](methodology.md)
- [Synthesis memos](synthesis_memos/)

## What's next

Act III: preference pair construction (Day 4)
Act IV: SimPO training on Colab T4, ablations (Days 5–6)
Act V: HuggingFace publication, blog post, community engagement (Day 7)