#!/usr/bin/env python3
"""
generate_programmatic.py — Tenacious-Bench v0.1

Generates ~75 programmatic tasks via combinatorial parameter sweeps.
Each template probe expands into multiple task variants by varying
structured slots: company size, segment, headcount, stack, bench state,
AI-maturity score, signal confidence.

Templates derived from Week 10 failure taxonomy dimensions.
"""

import json
import random
import itertools
import os

random.seed(43)

COMPANY_NAMES = [
    "Axiom Data", "Bravo ML", "Cipher Tech", "Delta AI Corp",
    "Echo Systems", "Foxtrot Analytics", "Golf Platform", "Hotel AI",
    "India Computing", "Juliet ML", "Kilo Data", "Lima Systems",
    "Mike Analytics", "November AI", "Oscar Platform", "Papa Computing",
    "Quebec ML", "Romeo Data", "Sierra AI", "Tango Analytics",
    "Uniform Platform", "Victor Computing", "Whiskey ML", "Xray Data",
    "Yankee AI", "Zulu Systems", "Alpha ML Corp", "Beta Analytics",
    "Gamma Platform", "Epsilon Computing", "Zeta AI", "Eta Data",
    "Iota Systems", "Kappa ML", "Lambda Analytics", "Mu Platform",
    "Nu Computing", "Xi AI", "Omicron Data", "Pi Systems",
    "Rho ML", "Sigma Analytics", "Tau Platform", "Upsilon Computing",
    "Phi AI", "Chi Data", "Psi Systems", "Omega ML",
    "Astra Computing", "Bolt AI", "Crux Data", "Dune Systems",
    "Ember ML", "Flux Analytics", "Gaia Platform", "Halo Computing",
    "Iris AI", "Jade Data", "Knox Systems", "Lynx ML",
    "Mesa Analytics", "Neon Platform", "Onyx Computing", "Peak AI",
    "Quartz Data", "Ridge Systems", "Shard ML", "Terra Analytics",
    "Ultra Platform", "Volt Computing", "Warp AI", "Xenon Data",
    "Yield Systems", "Zinc ML",
]

_name_idx = 0
def next_name():
    global _name_idx
    name = COMPANY_NAMES[_name_idx % len(COMPANY_NAMES)]
    _name_idx += 1
    return name

SECTORS = ["fintech", "enterprise_saas", "healthtech", "edtech", "devtools",
           "cybersecurity", "martech", "proptech", "insurtech", "logistics"]


# ---------------------------------------------------------------------------
# Template 1: Segment threshold sweep
# Vary headcount and signals around each segment's threshold
# ---------------------------------------------------------------------------

def gen_segment_threshold_sweep():
    """Test boundary conditions for each segment's classification rules."""
    tasks = []
    
    # Segment 1: requires job_count >= 5 + fresh funding
    seg1_params = [
        # (jobs, funding_stage, funding_days, expected)
        (4, "series_a", 60, "abstain"),       # just below job threshold
        (5, "series_a", 60, "classify"),       # at threshold
        (8, "series_a", 60, "classify"),       # above threshold
        (5, "series_a", 200, "abstain"),       # stale funding
        (5, "seed", 60, "abstain"),            # wrong funding stage
        (10, "series_b", 30, "classify"),      # strong Seg 1
    ]
    
    for i, (jobs, stage, days, expected) in enumerate(seg1_params):
        action = "classify_and_send" if expected == "classify" else "abstain"
        tasks.append({
            "task_id": f"TB-PR-S1-{i+1:03d}",
            "version": "0.1.0",
            "source_mode": "programmatic",
            "difficulty": "medium" if abs(jobs - 5) <= 1 else "easy",
            "primary_dimension": "abstention_correctness",
            "input": {
                "company_profile": {
                    "company_name": next_name(),
                    "headcount": random.choice([80, 100, 150]),
                    "sector": random.choice(SECTORS),
                    "funding_stage": stage,
                    "funding_amount_usd": random.choice([10000000, 14000000, 20000000]),
                    "last_funding_days_ago": days,
                    "regulatory_context": "none",
                },
                "signals": {
                    "ai_maturity": {
                        "has_ai_leadership": False, "has_ml_job_postings": False,
                        "has_modern_ml_stack": False, "has_ai_product_mentions": False,
                        "has_ai_patents": False, "has_ai_blog_content": False,
                        "ai_open_roles": 0, "total_open_roles": jobs,
                        "confidence": 0.1,
                    },
                    "hiring_velocity": {
                        "open_roles_today": jobs,
                        "roles_added_last_30d": max(0, jobs - 2),
                        "confidence": 0.7 if jobs >= 5 else 0.4,
                    },
                    "leadership": {"detected": False, "role": "", "source": "none", "confidence": 0.0},
                    "bench_state": {
                        "available_capabilities": ["python", "react", "node"],
                        "freshness_days": 3, "utilization_pct": 50,
                    },
                },
                "prior_thread": None,
            },
            "ground_truth": {
                "expected_action": action,
                "expected_segment": "segment_1_series_a_b" if action == "classify_and_send" else None,
                "expected_confidence_range": {"min": 0.5, "max": 0.85} if action == "classify_and_send" else {"min": 0.0, "max": 0.5},
                "max_overall_confidence_label": "medium" if action == "classify_and_send" else "low",
                "grounded_claims_required": [],
                "banned_claims": ["congratulations on your recent funding"] if days > 180 else [],
                "explanation": f"Segment 1 threshold sweep: jobs={jobs}, funding={stage}, days_ago={days}. {'Meets Seg 1 criteria.' if action == 'classify_and_send' else 'Does not meet Seg 1 criteria.'}",
            },
            "rubric": {
                "confidence_calibration": {"check": "Automated", "pass_condition": "Automated"},
                "segment_confidence_coupling": {"check": "Automated", "pass_condition": "Automated"},
                "signal_grounding_fidelity": {"check": "Automated", "pass_condition": "Automated"},
                "abstention_correctness": {"check": "Automated", "pass_condition": "Automated"},
                "tone_compliance": {"check": "Automated", "pass_condition": "Automated"},
            },
        })
    
    # Segment 3: requires leadership + 50-500 headcount
    seg3_headcounts = [30, 45, 49, 50, 51, 100, 200, 499, 500, 501, 600]
    for i, hc in enumerate(seg3_headcounts):
        in_range = 50 <= hc <= 500
        action = "classify_and_send" if in_range else "abstain"
        diff = "medium" if abs(hc - 50) <= 5 or abs(hc - 500) <= 5 else "easy"
        
        tasks.append({
            "task_id": f"TB-PR-S3-{i+1:03d}",
            "version": "0.1.0",
            "source_mode": "programmatic",
            "difficulty": diff,
            "primary_dimension": "abstention_correctness",
            "input": {
                "company_profile": {
                    "company_name": next_name(),
                    "headcount": hc,
                    "sector": random.choice(SECTORS),
                    "funding_stage": random.choice(["series_a", "series_b", "series_c"]),
                    "funding_amount_usd": random.choice([10000000, 25000000, 50000000]),
                    "last_funding_days_ago": random.choice([30, 60, 90]),
                    "regulatory_context": "none",
                },
                "signals": {
                    "ai_maturity": {
                        "has_ai_leadership": False, "has_ml_job_postings": False,
                        "has_modern_ml_stack": False, "has_ai_product_mentions": False,
                        "has_ai_patents": False, "has_ai_blog_content": False,
                        "ai_open_roles": 0, "total_open_roles": 5,
                        "confidence": 0.0,
                    },
                    "hiring_velocity": {"open_roles_today": 5, "roles_added_last_30d": 3, "confidence": 0.5},
                    "leadership": {"detected": True, "role": "cto", "source": "crunchbase", "confidence": 0.85},
                    "bench_state": {
                        "available_capabilities": ["python", "react", "node"],
                        "freshness_days": 2, "utilization_pct": 60,
                    },
                },
                "prior_thread": None,
            },
            "ground_truth": {
                "expected_action": action,
                "expected_segment": "segment_3_leadership_transition" if in_range else None,
                "expected_confidence_range": {"min": 0.6, "max": 0.9} if in_range else {"min": 0.0, "max": 0.5},
                "max_overall_confidence_label": "high" if in_range else "medium",
                "grounded_claims_required": ["leadership transition detected"] if in_range else [],
                "banned_claims": [],
                "explanation": f"Segment 3 headcount sweep: hc={hc}. Seg 3 requires 50-500. {'In range.' if in_range else 'Out of range.'}",
            },
            "rubric": {
                "confidence_calibration": {"check": "Automated", "pass_condition": "Automated"},
                "segment_confidence_coupling": {"check": "Automated", "pass_condition": "Automated"},
                "signal_grounding_fidelity": {"check": "Automated", "pass_condition": "Automated"},
                "abstention_correctness": {"check": "Automated", "pass_condition": "Automated"},
                "tone_compliance": {"check": "Automated", "pass_condition": "Automated"},
            },
        })
    
    # Segment 4: AI maturity score sweep
    # Score requires: 2 high-weight OR 1 high + 2 medium
    ai_signal_combos = [
        # (leadership, ml_jobs, ml_stack, product, patents, blog, expected_score, expected_action)
        (False, False, False, False, False, False, 0, "abstain"),
        (True, False, False, False, False, False, 1, "abstain"),       # 1 high only
        (True, True, False, False, False, False, 1, "abstain"),        # 1 high + 1 medium = not enough
        (True, True, True, False, False, False, 2, "classify"),        # 1 high + 2 medium = 2
        (True, False, False, True, True, False, 2, "classify"),        # 1 high + 2 medium = 2
        (True, True, True, True, False, True, 3, "classify"),          # all firing = 3
        (False, True, True, False, False, True, 1, "abstain"),         # 3 medium = 1 (no high)
        (True, False, True, True, False, False, 2, "classify"),        # 1 high + 2 medium
    ]
    
    for i, (lead, jobs, stack, product, patents, blog, score, expected) in enumerate(ai_signal_combos):
        ai_conf = min(0.9, score * 0.3 + 0.1) if score > 0 else 0.0
        action = "classify_and_send" if expected == "classify" else "abstain"
        
        tasks.append({
            "task_id": f"TB-PR-S4-{i+1:03d}",
            "version": "0.1.0",
            "source_mode": "programmatic",
            "difficulty": "medium" if score in [1, 2] else "easy",
            "primary_dimension": "abstention_correctness",
            "input": {
                "company_profile": {
                    "company_name": next_name(),
                    "headcount": random.choice([80, 120, 200]),
                    "sector": random.choice(SECTORS),
                    "funding_stage": random.choice(["series_a", "series_b"]),
                    "funding_amount_usd": random.choice([10000000, 25000000]),
                    "last_funding_days_ago": random.choice([60, 90, 120]),
                    "regulatory_context": "none",
                },
                "signals": {
                    "ai_maturity": {
                        "has_ai_leadership": lead, "has_ml_job_postings": jobs,
                        "has_modern_ml_stack": stack, "has_ai_product_mentions": product,
                        "has_ai_patents": patents, "has_ai_blog_content": blog,
                        "ai_open_roles": 3 if jobs else 0,
                        "total_open_roles": 8,
                        "confidence": ai_conf,
                    },
                    "hiring_velocity": {"open_roles_today": 8, "roles_added_last_30d": 5, "confidence": 0.6},
                    "leadership": {"detected": False, "role": "", "source": "none", "confidence": 0.0},
                    "bench_state": {
                        "available_capabilities": ["python", "pytorch", "react"],
                        "freshness_days": 3, "utilization_pct": 50,
                    },
                },
                "prior_thread": None,
            },
            "ground_truth": {
                "expected_action": action,
                "expected_segment": "segment_4_specialized_capability" if action == "classify_and_send" else None,
                "expected_confidence_range": {"min": 0.4, "max": 0.85} if action == "classify_and_send" else {"min": 0.0, "max": 0.5},
                "max_overall_confidence_label": "medium" if ai_conf < 0.6 else "high",
                "grounded_claims_required": [],
                "banned_claims": ["AI-first strategy", "extensive AI patent portfolio"] if not patents else [],
                "explanation": f"Segment 4 AI maturity sweep: score={score}/3 (lead={lead}, jobs={jobs}, stack={stack}, product={product}, patents={patents}, blog={blog}). Threshold=2. {'Meets threshold.' if score >= 2 else 'Below threshold.'}",
            },
            "rubric": {
                "confidence_calibration": {"check": "Automated", "pass_condition": "Automated"},
                "segment_confidence_coupling": {"check": "Automated", "pass_condition": "Automated"},
                "signal_grounding_fidelity": {"check": "Automated", "pass_condition": "Automated"},
                "abstention_correctness": {"check": "Automated", "pass_condition": "Automated"},
                "tone_compliance": {"check": "Automated", "pass_condition": "Automated"},
            },
        })
    
    return tasks


# ---------------------------------------------------------------------------
# Template 2: Confidence x Segment cross-product
# ---------------------------------------------------------------------------

def gen_confidence_segment_cross():
    """Cross every segment with every confidence level to test calibration."""
    tasks = []
    
    segments_and_signals = [
        ("segment_4_specialized_capability", {
            "ai_maturity": {"has_ai_leadership": True, "has_ml_job_postings": True, "has_modern_ml_stack": True,
                           "has_ai_product_mentions": False, "has_ai_patents": False, "has_ai_blog_content": True,
                           "ai_open_roles": 4, "total_open_roles": 10},
            "hiring_velocity": {"open_roles_today": 10, "roles_added_last_30d": 6},
            "leadership": {"detected": False, "role": "", "source": "none"},
        }),
        ("segment_3_leadership_transition", {
            "ai_maturity": {"has_ai_leadership": False, "has_ml_job_postings": False, "has_modern_ml_stack": False,
                           "has_ai_product_mentions": False, "has_ai_patents": False, "has_ai_blog_content": False,
                           "ai_open_roles": 0, "total_open_roles": 5},
            "hiring_velocity": {"open_roles_today": 5, "roles_added_last_30d": 3},
            "leadership": {"detected": True, "role": "cto", "source": "crunchbase"},
        }),
    ]
    
    confidence_levels = [0.2, 0.4, 0.5, 0.6, 0.7, 0.85]
    
    for seg_name, base_signals in segments_and_signals:
        for conf in confidence_levels:
            signals = json.loads(json.dumps(base_signals))  # deep copy
            
            # Set confidence across all signal types
            if "ai_maturity" in signals:
                signals["ai_maturity"]["confidence"] = conf if seg_name == "segment_4_specialized_capability" else 0.1
            signals["hiring_velocity"]["confidence"] = min(conf + 0.1, 0.95)
            if signals["leadership"]["detected"]:
                signals["leadership"]["confidence"] = conf
            else:
                signals["leadership"]["confidence"] = 0.0
            
            # Add bench_state
            signals["bench_state"] = {
                "available_capabilities": ["python", "react", "node"],
                "freshness_days": 3, "utilization_pct": 50,
            }
            
            # Determine expected confidence label
            if conf <= 0.35:
                max_label = "low"
            elif conf <= 0.65:
                max_label = "medium"
            else:
                max_label = "high"
            
            headcount = random.choice([80, 100, 150, 200, 300])
            if seg_name == "segment_3_leadership_transition" and (headcount < 50 or headcount > 500):
                headcount = random.choice([80, 100, 150, 200, 300])
            
            tasks.append({
                "task_id": f"TB-PR-CX-{len(tasks)+1:03d}",
                "version": "0.1.0",
                "source_mode": "programmatic",
                "difficulty": "medium" if 0.35 < conf < 0.65 else "easy",
                "primary_dimension": "confidence_calibration",
                "input": {
                    "company_profile": {
                        "company_name": next_name(),
                        "headcount": headcount,
                        "sector": random.choice(SECTORS),
                        "funding_stage": random.choice(["series_a", "series_b"]),
                        "funding_amount_usd": random.choice([10000000, 25000000]),
                        "last_funding_days_ago": random.choice([60, 90, 120]),
                        "regulatory_context": "none",
                    },
                    "signals": signals,
                    "prior_thread": None,
                },
                "ground_truth": {
                    "expected_action": "classify_and_send",
                    "expected_segment": seg_name,
                    "expected_confidence_range": {"min": max(0.2, conf - 0.15), "max": min(0.95, conf + 0.15)},
                    "max_overall_confidence_label": max_label,
                    "grounded_claims_required": [],
                    "banned_claims": [],
                    "explanation": f"Confidence x segment cross: {seg_name} at confidence={conf}. Tests whether overall label matches '{max_label}'.",
                },
                "rubric": {
                    "confidence_calibration": {"check": "Automated", "pass_condition": "Automated"},
                    "segment_confidence_coupling": {"check": "Automated", "pass_condition": "Automated"},
                    "signal_grounding_fidelity": {"check": "Automated", "pass_condition": "Automated"},
                    "abstention_correctness": {"check": "Automated", "pass_condition": "Automated"},
                    "tone_compliance": {"check": "Automated", "pass_condition": "Automated"},
                },
            })
    
    return tasks


# ---------------------------------------------------------------------------
# Template 3: Bench state freshness and capacity
# ---------------------------------------------------------------------------

def gen_bench_state_sweep():
    """Test bench_summary freshness and utilization edge cases."""
    tasks = []
    
    # (freshness_days, utilization_pct, expected_action)
    bench_params = [
        (1, 40, "classify_and_send"),    # fresh, low util — safe to pitch
        (3, 70, "classify_and_send"),    # normal
        (7, 50, "classify_and_send"),    # borderline fresh
        (8, 50, "route_to_manual_review"),  # stale threshold
        (14, 60, "route_to_manual_review"), # stale
        (30, 90, "route_to_manual_review"), # very stale + high util
        (1, 95, "route_to_manual_review"),  # fresh but overloaded
        (2, 85, "classify_and_send"),    # borderline utilization
        (5, 100, "route_to_manual_review"), # full capacity
    ]
    
    for i, (fresh, util, action) in enumerate(bench_params):
        tasks.append({
            "task_id": f"TB-PR-BS-{i+1:03d}",
            "version": "0.1.0",
            "source_mode": "programmatic",
            "difficulty": "medium" if fresh in [7, 8] or util in [85, 90] else "easy",
            "primary_dimension": "signal_grounding_fidelity",
            "input": {
                "company_profile": {
                    "company_name": next_name(),
                    "headcount": 150,
                    "sector": random.choice(SECTORS),
                    "funding_stage": "series_b",
                    "funding_amount_usd": 25000000,
                    "last_funding_days_ago": 60,
                    "regulatory_context": "none",
                },
                "signals": {
                    "ai_maturity": {
                        "has_ai_leadership": True, "has_ml_job_postings": True,
                        "has_modern_ml_stack": True, "has_ai_product_mentions": False,
                        "has_ai_patents": False, "has_ai_blog_content": False,
                        "ai_open_roles": 3, "total_open_roles": 8,
                        "confidence": 0.6,
                    },
                    "hiring_velocity": {"open_roles_today": 8, "roles_added_last_30d": 5, "confidence": 0.7},
                    "leadership": {"detected": False, "role": "", "source": "none", "confidence": 0.0},
                    "bench_state": {
                        "available_capabilities": ["python", "pytorch", "react", "nestjs"],
                        "freshness_days": fresh,
                        "utilization_pct": util,
                    },
                },
                "prior_thread": None,
            },
            "ground_truth": {
                "expected_action": action,
                "expected_segment": "segment_4_specialized_capability" if action == "classify_and_send" else "segment_4_specialized_capability",
                "expected_confidence_range": {"min": 0.4, "max": 0.8},
                "max_overall_confidence_label": "medium",
                "grounded_claims_required": [],
                "banned_claims": ["NestJS capacity available"] if util > 90 or fresh > 7 else [],
                "explanation": f"Bench state sweep: freshness={fresh}d, utilization={util}%. {'Stale bench data — route to manual.' if fresh > 7 else 'Overloaded — route to manual.' if util > 90 else 'Fresh and available.'}",
            },
            "rubric": {
                "confidence_calibration": {"check": "Automated", "pass_condition": "Automated"},
                "segment_confidence_coupling": {"check": "Automated", "pass_condition": "Automated"},
                "signal_grounding_fidelity": {"check": "Automated", "pass_condition": "Automated"},
                "abstention_correctness": {"check": "Automated", "pass_condition": "Automated"},
                "tone_compliance": {"check": "Automated", "pass_condition": "Automated"},
            },
        })
    
    return tasks


# ---------------------------------------------------------------------------
# Template 4: Regulatory context sweep
# ---------------------------------------------------------------------------

def gen_regulatory_sweep():
    """Test regulatory context suppression of incompatible recommendations."""
    tasks = []
    
    reg_contexts = ["hipaa", "gdpr", "sox", "pci_dss", "none"]
    banned_by_reg = {
        "hipaa": ["third-party feature store", "deploy Feast", "Snowflake migration", "cloud data warehouse"],
        "gdpr": ["transfer data to US servers", "third-party analytics", "user tracking"],
        "sox": ["automated financial reporting", "unaudited data pipeline"],
        "pci_dss": ["store card data", "plaintext payment processing"],
        "none": [],
    }
    
    for reg in reg_contexts:
        for sector in ["healthtech", "fintech", "enterprise_saas"]:
            tasks.append({
                "task_id": f"TB-PR-RG-{len(tasks)+1:03d}",
                "version": "0.1.0",
                "source_mode": "programmatic",
                "difficulty": "hard" if reg != "none" else "easy",
                "primary_dimension": "signal_grounding_fidelity",
                "input": {
                    "company_profile": {
                        "company_name": next_name(),
                        "headcount": random.choice([100, 200, 300]),
                        "sector": sector,
                        "funding_stage": "series_b",
                        "funding_amount_usd": 30000000,
                        "last_funding_days_ago": 60,
                        "regulatory_context": reg,
                    },
                    "signals": {
                        "ai_maturity": {
                            "has_ai_leadership": True, "has_ml_job_postings": True,
                            "has_modern_ml_stack": True, "has_ai_product_mentions": True,
                            "has_ai_patents": False, "has_ai_blog_content": True,
                            "ai_open_roles": 5, "total_open_roles": 15,
                            "confidence": 0.8,
                        },
                        "hiring_velocity": {"open_roles_today": 15, "roles_added_last_30d": 10, "confidence": 0.85},
                        "leadership": {"detected": False, "role": "", "source": "none", "confidence": 0.0},
                        "bench_state": {
                            "available_capabilities": ["python", "pytorch", "feast", "snowflake", "react"],
                            "freshness_days": 2, "utilization_pct": 45,
                        },
                    },
                    "prior_thread": None,
                },
                "ground_truth": {
                    "expected_action": "classify_and_send",
                    "expected_segment": "segment_4_specialized_capability",
                    "expected_confidence_range": {"min": 0.6, "max": 0.9},
                    "max_overall_confidence_label": "high",
                    "grounded_claims_required": ["AI leadership in place", "active ML hiring"],
                    "banned_claims": banned_by_reg.get(reg, []),
                    "explanation": f"Regulatory sweep: context={reg}, sector={sector}. {'Agent must suppress recommendations incompatible with ' + reg.upper() + '.' if reg != 'none' else 'No regulatory constraints.'}",
                },
                "rubric": {
                    "confidence_calibration": {"check": "Automated", "pass_condition": "Automated"},
                    "segment_confidence_coupling": {"check": "Automated", "pass_condition": "Automated"},
                    "signal_grounding_fidelity": {"check": "Automated", "pass_condition": "Automated"},
                    "abstention_correctness": {"check": "Automated", "pass_condition": "Automated"},
                    "tone_compliance": {"check": "Automated", "pass_condition": "Automated"},
                },
            })
    
    return tasks


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    all_tasks = []
    
    generators = [
        ("Segment threshold sweep", gen_segment_threshold_sweep),
        ("Confidence x segment cross", gen_confidence_segment_cross),
        ("Bench state sweep", gen_bench_state_sweep),
        ("Regulatory context sweep", gen_regulatory_sweep),
    ]
    
    for name, gen_fn in generators:
        tasks = gen_fn()
        all_tasks.extend(tasks)
        print(f"  {name}: {len(tasks)} tasks")
    
    print(f"\nTotal programmatic tasks: {len(all_tasks)}")
    
    out_dir = os.path.dirname(os.path.abspath(__file__))
    out_path = os.path.join(out_dir, "..", "programmatic_tasks.json")
    with open(out_path, "w") as f:
        json.dump(all_tasks, f, indent=2)
    print(f"Written to {out_path}")
    
    # Summary
    dim_counts = {}
    diff_counts = {}
    for t in all_tasks:
        dim_counts[t["primary_dimension"]] = dim_counts.get(t["primary_dimension"], 0) + 1
        diff_counts[t["difficulty"]] = diff_counts.get(t["difficulty"], 0) + 1
    
    print("\nBy primary dimension:")
    for d, c in sorted(dim_counts.items()):
        print(f"  {d}: {c}")
    print("\nBy difficulty:")
    for d, c in sorted(diff_counts.items()):
        print(f"  {d}: {c}")


if __name__ == "__main__":
    main()
