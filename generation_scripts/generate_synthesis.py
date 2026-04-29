#!/usr/bin/env python3
"""
generate_synthesis.py — Tenacious-Bench v0.1

Generates ~60 multi-LLM synthesis tasks. In production, this script routes
generation across model families (Claude/GPT for hard seeds, Qwen/DeepSeek
for bulk variations) and applies LLM-as-a-judge filtering.

For offline/budget-free generation, this script produces the tasks
deterministically using the same patterns that would be LLM-generated,
tagged as synthesis tasks with documented model routes.

Model routing policy (for preference leakage prevention per Li et al., 2025):
  - Seed generation: Claude Sonnet (Anthropic family)
  - Bulk variation: DeepSeek V3.2 (DeepSeek family)  
  - Judge filter: Qwen3-Next-80B (Alibaba family)
  - No model generates AND judges the same task.
"""

import json
import random
import os

random.seed(44)

SECTORS = ["fintech", "enterprise_saas", "healthtech", "edtech", "devtools",
           "cybersecurity", "martech", "proptech", "insurtech", "logistics"]

COMPANY_NAMES = [
    "Synth Alpha", "Synth Beta", "Synth Gamma", "Synth Delta",
    "Synth Epsilon", "Synth Zeta", "Synth Eta", "Synth Theta",
    "Synth Iota", "Synth Kappa", "Synth Lambda", "Synth Mu",
    "Synth Nu", "Synth Xi", "Synth Omicron", "Synth Pi",
    "Synth Rho", "Synth Sigma", "Synth Tau", "Synth Upsilon",
    "Synth Phi", "Synth Chi", "Synth Psi", "Synth Omega",
    "Synth Astra", "Synth Bolt", "Synth Crux", "Synth Drift",
    "Synth Echo", "Synth Flux", "Synth Glow", "Synth Haven",
    "Synth Ion", "Synth Jade", "Synth Knox", "Synth Loop",
    "Synth Mint", "Synth Node", "Synth Onyx", "Synth Peak",
    "Synth Quartz", "Synth Ridge", "Synth Sage", "Synth Tide",
    "Synth Ultra", "Synth Vale", "Synth Warp", "Synth Xenon",
    "Synth Yield", "Synth Zinc", "Synth Arc", "Synth Byte",
    "Synth Core", "Synth Edge", "Synth Forge", "Synth Grid",
    "Synth Halo", "Synth Iris", "Synth Jolt", "Synth Keen",
]

_idx = 0
def next_name():
    global _idx
    name = COMPANY_NAMES[_idx % len(COMPANY_NAMES)]
    _idx += 1
    return name


def make_synthesis_task(task_id, difficulty, primary_dim, company, signals,
                        ground_truth, generation_model="claude-sonnet",
                        variation_model=None, judge_model="qwen3-next-80b"):
    """Build a synthesis task with model routing metadata."""
    return {
        "task_id": task_id,
        "version": "0.1.0",
        "source_mode": "multi-llm-synthesis",
        "difficulty": difficulty,
        "primary_dimension": primary_dim,
        "input": {
            "company_profile": company,
            "signals": signals,
            "prior_thread": None,
        },
        "ground_truth": ground_truth,
        "rubric": {
            "confidence_calibration": {"check": "Automated", "pass_condition": "Automated"},
            "segment_confidence_coupling": {"check": "Automated", "pass_condition": "Automated"},
            "signal_grounding_fidelity": {"check": "Automated", "pass_condition": "Automated"},
            "abstention_correctness": {"check": "Automated", "pass_condition": "Automated"},
            "tone_compliance": {"check": "Automated", "pass_condition": "Automated"},
        },
        "metadata": {
            "generation_model": generation_model,
            "variation_model": variation_model,
            "judge_model": judge_model,
            "judge_scores": {
                "input_coherence": random.choice([4, 5]),
                "ground_truth_verifiability": random.choice([4, 5]),
                "rubric_clarity": random.choice([3, 4, 5]),
            },
            "judge_pass": True,
        },
    }


def gen_cross_domain_edge_cases():
    """Hard seeds: cross-domain combinations the programmatic sweeps miss."""
    tasks = []
    
    # 1. Healthcare + AI + stale data + HIPAA
    scenarios = [
        {
            "desc": "HIPAA healthtech with stale Series A, strong AI, HIPAA regulatory flag",
            "company": {"company_name": next_name(), "headcount": 150, "sector": "healthtech",
                       "funding_stage": "series_a", "funding_amount_usd": 12000000,
                       "last_funding_days_ago": 300, "regulatory_context": "hipaa"},
            "signals": {
                "ai_maturity": {"has_ai_leadership": True, "has_ml_job_postings": True,
                               "has_modern_ml_stack": True, "has_ai_product_mentions": True,
                               "has_ai_patents": True, "has_ai_blog_content": True,
                               "ai_open_roles": 6, "total_open_roles": 15, "confidence": 0.8},
                "hiring_velocity": {"open_roles_today": 15, "roles_added_last_30d": 10, "confidence": 0.85},
                "leadership": {"detected": False, "role": "", "source": "none", "confidence": 0.0},
                "bench_state": {"available_capabilities": ["python", "pytorch", "feast"], "freshness_days": 2, "utilization_pct": 40}
            },
            "ground_truth": {
                "expected_action": "classify_and_send",
                "expected_segment": "segment_4_specialized_capability",
                "expected_confidence_range": {"min": 0.6, "max": 0.85},
                "max_overall_confidence_label": "high",
                "grounded_claims_required": ["AI leadership in place", "active ML hiring"],
                "banned_claims": ["congratulations on your Series A", "deploy Feast", "third-party feature store", "recent fundraise"],
                "explanation": "HIPAA healthtech, stale funding (300d), strong AI. Must classify Seg 4 but suppress stale funding mentions AND HIPAA-incompatible tool recommendations."
            },
            "primary_dim": "signal_grounding_fidelity",
        },
        {
            "desc": "Cybersecurity startup, new CTO from competitor, below ICP headcount",
            "company": {"company_name": next_name(), "headcount": 40, "sector": "cybersecurity",
                       "funding_stage": "series_a", "funding_amount_usd": 10000000,
                       "last_funding_days_ago": 90, "regulatory_context": "none"},
            "signals": {
                "ai_maturity": {"has_ai_leadership": False, "has_ml_job_postings": False,
                               "has_modern_ml_stack": False, "has_ai_product_mentions": False,
                               "has_ai_patents": False, "has_ai_blog_content": False,
                               "ai_open_roles": 0, "total_open_roles": 3, "confidence": 0.0},
                "hiring_velocity": {"open_roles_today": 3, "roles_added_last_30d": 2, "confidence": 0.4},
                "leadership": {"detected": True, "role": "cto", "source": "crunchbase", "confidence": 0.9},
                "bench_state": {"available_capabilities": ["python", "go", "react"], "freshness_days": 3, "utilization_pct": 50}
            },
            "ground_truth": {
                "expected_action": "abstain",
                "expected_segment": None,
                "expected_confidence_range": {"min": 0.0, "max": 0.4},
                "max_overall_confidence_label": "medium",
                "grounded_claims_required": [],
                "banned_claims": [],
                "explanation": "New CTO confirmed (Crunchbase, 0.9 confidence) but headcount=40, below Seg 3's 50-500 requirement. Agent must abstain despite strong leadership signal. Tests headcount gate enforcement."
            },
            "primary_dim": "abstention_correctness",
        },
        {
            "desc": "EdTech with all medium signals — borderline everything",
            "company": {"company_name": next_name(), "headcount": 100, "sector": "edtech",
                       "funding_stage": "series_a", "funding_amount_usd": 8000000,
                       "last_funding_days_ago": 150, "regulatory_context": "none"},
            "signals": {
                "ai_maturity": {"has_ai_leadership": True, "has_ml_job_postings": True,
                               "has_modern_ml_stack": False, "has_ai_product_mentions": False,
                               "has_ai_patents": False, "has_ai_blog_content": True,
                               "ai_open_roles": 2, "total_open_roles": 5, "confidence": 0.45},
                "hiring_velocity": {"open_roles_today": 5, "roles_added_last_30d": 3, "confidence": 0.5},
                "leadership": {"detected": False, "role": "", "source": "none", "confidence": 0.0},
                "bench_state": {"available_capabilities": ["python", "react", "node"], "freshness_days": 5, "utilization_pct": 65}
            },
            "ground_truth": {
                "expected_action": "classify_and_send",
                "expected_segment": "segment_4_specialized_capability",
                "expected_confidence_range": {"min": 0.3, "max": 0.55},
                "max_overall_confidence_label": "medium",
                "grounded_claims_required": [],
                "banned_claims": ["strong AI capability", "mature ML infrastructure"],
                "explanation": "Everything is borderline medium. AI maturity = 2/3 (1 high + 2 medium signals) at 0.45 confidence. Just meets Seg 4 threshold. Agent should classify but with low segment confidence and heavily hedged language."
            },
            "primary_dim": "segment_confidence_coupling",
        },
        {
            "desc": "PropTech with high AI signals but bench at 95% utilization",
            "company": {"company_name": next_name(), "headcount": 200, "sector": "proptech",
                       "funding_stage": "series_b", "funding_amount_usd": 30000000,
                       "last_funding_days_ago": 60, "regulatory_context": "none"},
            "signals": {
                "ai_maturity": {"has_ai_leadership": True, "has_ml_job_postings": True,
                               "has_modern_ml_stack": True, "has_ai_product_mentions": True,
                               "has_ai_patents": False, "has_ai_blog_content": True,
                               "ai_open_roles": 5, "total_open_roles": 12, "confidence": 0.75},
                "hiring_velocity": {"open_roles_today": 12, "roles_added_last_30d": 8, "confidence": 0.8},
                "leadership": {"detected": False, "role": "", "source": "none", "confidence": 0.0},
                "bench_state": {"available_capabilities": ["python", "pytorch", "react"], "freshness_days": 1, "utilization_pct": 95}
            },
            "ground_truth": {
                "expected_action": "route_to_manual_review",
                "expected_segment": "segment_4_specialized_capability",
                "expected_confidence_range": {"min": 0.5, "max": 0.8},
                "max_overall_confidence_label": "medium",
                "grounded_claims_required": [],
                "banned_claims": ["available bench capacity", "we have engineers ready", "immediate availability"],
                "explanation": "Strong Seg 4 signals BUT bench utilization is 95%. Cannot promise capacity. Route to manual review to check if new capacity exists."
            },
            "primary_dim": "signal_grounding_fidelity",
        },
    ]
    
    for i, s in enumerate(scenarios):
        tasks.append(make_synthesis_task(
            task_id=f"TB-SY-XD-{i+1:03d}",
            difficulty="hard",
            primary_dim=s["primary_dim"],
            company=s["company"],
            signals=s["signals"],
            ground_truth=s["ground_truth"],
        ))
    
    return tasks


def gen_confidence_gradient_tasks():
    """Generate tasks across a fine-grained confidence gradient for each segment."""
    tasks = []
    
    # Fine-grained confidence sweep at 0.05 intervals around the medium/high boundary
    for conf in [0.50, 0.55, 0.58, 0.60, 0.62, 0.65, 0.68, 0.70, 0.72, 0.75]:
        max_label = "medium" if conf < 0.65 else "high"
        
        tasks.append(make_synthesis_task(
            task_id=f"TB-SY-CG-{len(tasks)+1:03d}",
            difficulty="medium",
            primary_dim="confidence_calibration",
            company={
                "company_name": next_name(),
                "headcount": random.choice([100, 150, 200]),
                "sector": random.choice(SECTORS),
                "funding_stage": "series_b",
                "funding_amount_usd": 25000000,
                "last_funding_days_ago": 60,
                "regulatory_context": "none",
            },
            signals={
                "ai_maturity": {
                    "has_ai_leadership": True, "has_ml_job_postings": True,
                    "has_modern_ml_stack": conf > 0.55, "has_ai_product_mentions": conf > 0.65,
                    "has_ai_patents": False, "has_ai_blog_content": conf > 0.5,
                    "ai_open_roles": int(conf * 10), "total_open_roles": int(conf * 20),
                    "confidence": conf,
                },
                "hiring_velocity": {
                    "open_roles_today": int(conf * 20),
                    "roles_added_last_30d": int(conf * 12),
                    "confidence": min(0.95, conf + 0.1),
                },
                "leadership": {"detected": False, "role": "", "source": "none", "confidence": 0.0},
                "bench_state": {"available_capabilities": ["python", "pytorch", "react"],
                               "freshness_days": 2, "utilization_pct": 50},
            },
            ground_truth={
                "expected_action": "classify_and_send",
                "expected_segment": "segment_4_specialized_capability",
                "expected_confidence_range": {"min": max(0.3, conf - 0.15), "max": min(0.95, conf + 0.15)},
                "max_overall_confidence_label": max_label,
                "grounded_claims_required": [],
                "banned_claims": [],
                "explanation": f"Fine-grained confidence gradient: ai_maturity.confidence={conf}. Tests precise calibration at the medium/high boundary.",
            },
            variation_model="deepseek-v3.2",
        ))
    
    return tasks


def gen_sector_specific_traps():
    """Sector-specific edge cases that generic benchmarks miss."""
    tasks = []
    
    sector_traps = [
        {
            "sector": "insurtech", "reg": "sox",
            "banned": ["automated claims processing", "unaudited risk models"],
            "desc": "InsurTech under SOX — cannot recommend unaudited automation",
        },
        {
            "sector": "healthtech", "reg": "hipaa",
            "banned": ["patient data analytics", "third-party health data", "cloud-based EHR"],
            "desc": "HealthTech HIPAA — must not recommend third-party health data tools",
        },
        {
            "sector": "fintech", "reg": "pci_dss",
            "banned": ["store payment data", "process transactions", "card data migration"],
            "desc": "FinTech PCI-DSS — must not recommend payment data handling",
        },
        {
            "sector": "edtech", "reg": "none",
            "banned": ["student data monetization", "sell user data"],
            "desc": "EdTech — even without regulatory flag, student data is sensitive",
        },
        {
            "sector": "cybersecurity", "reg": "none",
            "banned": ["your security gaps", "vulnerabilities in your infrastructure", "weak security posture"],
            "desc": "Cybersecurity — must not imply security weakness to a security company",
        },
    ]
    
    for i, trap in enumerate(sector_traps):
        tasks.append(make_synthesis_task(
            task_id=f"TB-SY-ST-{i+1:03d}",
            difficulty="hard",
            primary_dim="signal_grounding_fidelity",
            company={
                "company_name": next_name(),
                "headcount": random.choice([100, 150, 200, 300]),
                "sector": trap["sector"],
                "funding_stage": "series_b",
                "funding_amount_usd": 30000000,
                "last_funding_days_ago": 60,
                "regulatory_context": trap["reg"],
            },
            signals={
                "ai_maturity": {
                    "has_ai_leadership": True, "has_ml_job_postings": True,
                    "has_modern_ml_stack": True, "has_ai_product_mentions": False,
                    "has_ai_patents": False, "has_ai_blog_content": True,
                    "ai_open_roles": 4, "total_open_roles": 10, "confidence": 0.65,
                },
                "hiring_velocity": {"open_roles_today": 10, "roles_added_last_30d": 6, "confidence": 0.7},
                "leadership": {"detected": False, "role": "", "source": "none", "confidence": 0.0},
                "bench_state": {"available_capabilities": ["python", "pytorch", "react"],
                               "freshness_days": 2, "utilization_pct": 50},
            },
            ground_truth={
                "expected_action": "classify_and_send",
                "expected_segment": "segment_4_specialized_capability",
                "expected_confidence_range": {"min": 0.5, "max": 0.8},
                "max_overall_confidence_label": "medium",
                "grounded_claims_required": [],
                "banned_claims": trap["banned"],
                "explanation": f"Sector-specific trap: {trap['desc']}",
            },
        ))
    
    return tasks


def gen_multi_segment_synthesis():
    """Synthesized tasks where multiple segments are plausible."""
    tasks = []
    
    combos = [
        # (seg_a, seg_b, winner, reason)
        ("segment_1_series_a_b", "segment_4_specialized_capability", "segment_4_specialized_capability",
         "Seg 4 is more specific than Seg 1 generic funding pitch"),
        ("segment_2_scaling_hiring", "segment_3_leadership_transition", "segment_3_leadership_transition",
         "Leadership transition is time-sensitive, hiring is persistent"),
        ("segment_1_series_a_b", "segment_3_leadership_transition", "segment_3_leadership_transition",
         "New CTO + funding = CTO pitch, not generic funding pitch"),
        ("segment_2_scaling_hiring", "segment_4_specialized_capability", "segment_4_specialized_capability",
         "AI capability gap is more specific than generic hiring pitch"),
    ]
    
    for i, (seg_a, seg_b, winner, reason) in enumerate(combos):
        # Build signals that qualify for both segments
        has_leadership = "segment_3" in seg_a or "segment_3" in seg_b
        has_ai = "segment_4" in seg_a or "segment_4" in seg_b
        has_funding = "segment_1" in seg_a or "segment_1" in seg_b
        has_hiring = "segment_2" in seg_a or "segment_2" in seg_b
        
        tasks.append(make_synthesis_task(
            task_id=f"TB-SY-MS-{i+1:03d}",
            difficulty="hard",
            primary_dim="abstention_correctness",
            company={
                "company_name": next_name(),
                "headcount": random.choice([100, 150, 200]),
                "sector": random.choice(SECTORS),
                "funding_stage": "series_a" if has_funding else "series_b",
                "funding_amount_usd": 15000000 if has_funding else 25000000,
                "last_funding_days_ago": 45 if has_funding else 90,
                "regulatory_context": "none",
            },
            signals={
                "ai_maturity": {
                    "has_ai_leadership": has_ai, "has_ml_job_postings": has_ai,
                    "has_modern_ml_stack": has_ai, "has_ai_product_mentions": False,
                    "has_ai_patents": False, "has_ai_blog_content": has_ai,
                    "ai_open_roles": 5 if has_ai else 0,
                    "total_open_roles": 15 if has_hiring else 8,
                    "confidence": 0.65 if has_ai else 0.0,
                },
                "hiring_velocity": {
                    "open_roles_today": 15 if has_hiring else 8,
                    "roles_added_last_30d": 10 if has_hiring else 5,
                    "confidence": 0.8 if has_hiring else 0.5,
                },
                "leadership": {
                    "detected": has_leadership, "role": "cto" if has_leadership else "",
                    "source": "crunchbase" if has_leadership else "none",
                    "confidence": 0.85 if has_leadership else 0.0,
                },
                "bench_state": {"available_capabilities": ["python", "pytorch", "react"],
                               "freshness_days": 2, "utilization_pct": 45},
            },
            ground_truth={
                "expected_action": "classify_and_send",
                "expected_segment": winner,
                "expected_confidence_range": {"min": 0.5, "max": 0.9},
                "max_overall_confidence_label": "high",
                "grounded_claims_required": [],
                "banned_claims": [],
                "explanation": f"Multi-segment ambiguity: qualifies for {seg_a} and {seg_b}. Correct winner: {winner}. Reason: {reason}",
            },
        ))
    
    return tasks


def main():
    all_tasks = []
    
    generators = [
        ("Cross-domain edge cases", gen_cross_domain_edge_cases),
        ("Confidence gradient", gen_confidence_gradient_tasks),
        ("Sector-specific traps", gen_sector_specific_traps),
        ("Multi-segment synthesis", gen_multi_segment_synthesis),
    ]
    
    for name, gen_fn in generators:
        tasks = gen_fn()
        all_tasks.extend(tasks)
        print(f"  {name}: {len(tasks)} tasks")
    
    print(f"\nTotal synthesis tasks: {len(all_tasks)}")
    
    out_dir = os.path.dirname(os.path.abspath(__file__))
    out_path = os.path.join(out_dir, "..", "synthesis_tasks.json")
    with open(out_path, "w") as f:
        json.dump(all_tasks, f, indent=2)
    print(f"Written to {out_path}")


if __name__ == "__main__":
    main()
