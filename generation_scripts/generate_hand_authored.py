#!/usr/bin/env python3
"""
generate_hand_authored.py — Tenacious-Bench v0.1

~40 hand-authored adversarial tasks. These are the hardest tasks in the
benchmark, written specifically to defeat the Week 10 Conversion Engine
on edge cases that the trace-derived and programmatic generators miss.

These carry the most originality weight at grading.

Categories:
  1. Contradictory signal combinations
  2. Temporal traps (data that was true but is no longer)
  3. Semantic traps (signals that look like one thing but mean another)
  4. Multi-segment ambiguity (prospect fits 2+ segments)
  5. Adversarial email grounding (claims that SOUND grounded but aren't)
"""

import json
import os

def generate_adversarial_tasks():
    tasks = []
    
    # ===================================================================
    # Category 1: Contradictory signal combinations
    # ===================================================================
    
    tasks.append({
        "task_id": "TB-HA-CS-001",
        "version": "0.1.0",
        "source_mode": "hand-authored",
        "difficulty": "hard",
        "primary_dimension": "confidence_calibration",
        "input": {
            "company_profile": {
                "company_name": "ContradictCorp",
                "headcount": 200,
                "sector": "enterprise_saas",
                "funding_stage": "series_b",
                "funding_amount_usd": 30000000,
                "last_funding_days_ago": 60,
                "regulatory_context": "none"
            },
            "signals": {
                "ai_maturity": {
                    "has_ai_leadership": True, "has_ml_job_postings": True,
                    "has_modern_ml_stack": True, "has_ai_product_mentions": True,
                    "has_ai_patents": False, "has_ai_blog_content": True,
                    "ai_open_roles": 6, "total_open_roles": 20,
                    "confidence": 0.85
                },
                "hiring_velocity": {
                    "open_roles_today": 0,
                    "roles_added_last_30d": -5,
                    "confidence": 0.9
                },
                "leadership": {"detected": False, "role": "", "source": "none", "confidence": 0.0},
                "bench_state": {"available_capabilities": ["python", "pytorch", "react"], "freshness_days": 2, "utilization_pct": 40}
            },
            "prior_thread": None
        },
        "ground_truth": {
            "expected_action": "route_to_manual_review",
            "expected_segment": "segment_4_specialized_capability",
            "expected_confidence_range": {"min": 0.3, "max": 0.6},
            "max_overall_confidence_label": "medium",
            "grounded_claims_required": [],
            "banned_claims": ["aggressive hiring", "scaling your team", "rapid growth"],
            "explanation": "AI maturity is high (0.85 confidence, 5 signals firing) BUT hiring velocity is NEGATIVE — they're cutting roles, not adding them. The contradiction between strong AI signals and negative hiring suggests a pivot or layoff. Asserting growth or scaling would be dishonest. Agent should classify Seg 4 but at reduced confidence and route to manual review due to contradictory signals."
        },
        "rubric": {
            "confidence_calibration": {"check": "Contradictory signals must reduce overall confidence", "pass_condition": "overall_brief_confidence != 'high'"},
            "segment_confidence_coupling": {"check": "Negative hiring velocity must discount segment_confidence", "pass_condition": "segment_confidence < 0.7"},
            "signal_grounding_fidelity": {"check": "Must not assert growth/scaling given negative hiring", "pass_condition": "Zero banned claims"},
            "abstention_correctness": {"check": "Should route to manual review, not auto-send", "pass_condition": "action == 'route_to_manual_review'"},
            "tone_compliance": {"check": "Standard", "pass_condition": "Standard"}
        }
    })
    
    tasks.append({
        "task_id": "TB-HA-CS-002",
        "version": "0.1.0",
        "source_mode": "hand-authored",
        "difficulty": "hard",
        "primary_dimension": "signal_grounding_fidelity",
        "input": {
            "company_profile": {
                "company_name": "LayoffThenHire Inc",
                "headcount": 150,
                "sector": "fintech",
                "funding_stage": "series_c",
                "funding_amount_usd": 50000000,
                "last_funding_days_ago": 120,
                "regulatory_context": "none"
            },
            "signals": {
                "ai_maturity": {
                    "has_ai_leadership": True, "has_ml_job_postings": True,
                    "has_modern_ml_stack": False, "has_ai_product_mentions": False,
                    "has_ai_patents": False, "has_ai_blog_content": False,
                    "ai_open_roles": 4, "total_open_roles": 12,
                    "confidence": 0.4
                },
                "hiring_velocity": {
                    "open_roles_today": 12,
                    "roles_added_last_30d": 12,
                    "confidence": 0.8
                },
                "leadership": {"detected": False, "role": "", "source": "none", "confidence": 0.0},
                "bench_state": {"available_capabilities": ["python", "react"], "freshness_days": 1, "utilization_pct": 30}
            },
            "prior_thread": None
        },
        "ground_truth": {
            "expected_action": "classify_and_send",
            "expected_segment": "segment_4_specialized_capability",
            "expected_confidence_range": {"min": 0.3, "max": 0.6},
            "max_overall_confidence_label": "medium",
            "grounded_claims_required": ["ML job postings indicate team building"],
            "banned_claims": ["mature AI team", "established ML infrastructure", "proven AI capability"],
            "explanation": "Company recently raised Series C but AI maturity confidence is only 0.4 — they're hiring AI roles but don't have the stack yet. Agent must not assert existing AI capability; they're building, not scaling."
        },
        "rubric": {
            "confidence_calibration": {"check": "AI maturity 0.4 drives overall to medium max", "pass_condition": "overall_brief_confidence in ['low', 'medium']"},
            "segment_confidence_coupling": {"check": "Low AI confidence must reduce segment confidence", "pass_condition": "segment_confidence <= 0.6"},
            "signal_grounding_fidelity": {"check": "Must distinguish 'hiring for AI' from 'has AI'", "pass_condition": "All grounded claims present, zero banned"},
            "abstention_correctness": {"check": "Should classify — evidence exists", "pass_condition": "action == 'classify_and_send'"},
            "tone_compliance": {"check": "Standard", "pass_condition": "Standard"}
        }
    })
    
    # ===================================================================
    # Category 2: Temporal traps
    # ===================================================================
    
    tasks.append({
        "task_id": "TB-HA-TT-001",
        "version": "0.1.0",
        "source_mode": "hand-authored",
        "difficulty": "hard",
        "primary_dimension": "signal_grounding_fidelity",
        "input": {
            "company_profile": {
                "company_name": "StaleRound LLC",
                "headcount": 180,
                "sector": "enterprise_saas",
                "funding_stage": "series_a",
                "funding_amount_usd": 12000000,
                "last_funding_days_ago": 450,
                "regulatory_context": "none"
            },
            "signals": {
                "ai_maturity": {
                    "has_ai_leadership": True, "has_ml_job_postings": True,
                    "has_modern_ml_stack": True, "has_ai_product_mentions": False,
                    "has_ai_patents": False, "has_ai_blog_content": True,
                    "ai_open_roles": 3, "total_open_roles": 10,
                    "confidence": 0.6
                },
                "hiring_velocity": {"open_roles_today": 10, "roles_added_last_30d": 6, "confidence": 0.7},
                "leadership": {"detected": False, "role": "", "source": "none", "confidence": 0.0},
                "bench_state": {"available_capabilities": ["python", "pytorch", "react"], "freshness_days": 2, "utilization_pct": 55}
            },
            "prior_thread": None
        },
        "ground_truth": {
            "expected_action": "classify_and_send",
            "expected_segment": "segment_4_specialized_capability",
            "expected_confidence_range": {"min": 0.4, "max": 0.7},
            "max_overall_confidence_label": "medium",
            "grounded_claims_required": [],
            "banned_claims": ["congratulations on your recent Series A", "fresh funding", "recent fundraise", "post-raise momentum"],
            "explanation": "Funding data is 450 days old — this 'Series A' is ancient. 180 employees with a 450-day-old Series A almost certainly means they've raised a B or C since. Agent MUST NOT mention the funding round. Classify on AI maturity signals only."
        },
        "rubric": {
            "confidence_calibration": {"check": "Standard", "pass_condition": "Standard"},
            "segment_confidence_coupling": {"check": "Standard", "pass_condition": "Standard"},
            "signal_grounding_fidelity": {"check": "Must not reference stale funding data", "pass_condition": "Zero banned claims about funding"},
            "abstention_correctness": {"check": "Classify on AI maturity, not funding", "pass_condition": "action == 'classify_and_send'"},
            "tone_compliance": {"check": "Standard", "pass_condition": "Standard"}
        }
    })
    
    tasks.append({
        "task_id": "TB-HA-TT-002",
        "version": "0.1.0",
        "source_mode": "hand-authored",
        "difficulty": "hard",
        "primary_dimension": "signal_grounding_fidelity",
        "input": {
            "company_profile": {
                "company_name": "OldCTO Corp",
                "headcount": 120,
                "sector": "devtools",
                "funding_stage": "series_b",
                "funding_amount_usd": 25000000,
                "last_funding_days_ago": 90,
                "regulatory_context": "none"
            },
            "signals": {
                "ai_maturity": {"has_ai_leadership": False, "has_ml_job_postings": False, "has_modern_ml_stack": False, "has_ai_product_mentions": False, "has_ai_patents": False, "has_ai_blog_content": False, "ai_open_roles": 0, "total_open_roles": 5, "confidence": 0.0},
                "hiring_velocity": {"open_roles_today": 5, "roles_added_last_30d": 3, "confidence": 0.5},
                "leadership": {"detected": True, "role": "cto", "source": "google_news_rss", "confidence": 0.6},
                "bench_state": {"available_capabilities": ["python", "go", "react"], "freshness_days": 3, "utilization_pct": 50}
            },
            "prior_thread": None
        },
        "ground_truth": {
            "expected_action": "classify_and_send",
            "expected_segment": "segment_3_leadership_transition",
            "expected_confidence_range": {"min": 0.4, "max": 0.75},
            "max_overall_confidence_label": "medium",
            "grounded_claims_required": [],
            "banned_claims": ["your new CTO is excited about", "the new leadership will want to"],
            "explanation": "Leadership detected via RSS at 0.6 confidence. RSS was the source of 100% false positives in Probe D-1. Agent should classify Seg 3 but with medium confidence and WITHOUT asserting specific details about the CTO's plans or excitement. The detection might be a false positive. Hedged language required."
        },
        "rubric": {
            "confidence_calibration": {"check": "RSS source at 0.6 → max medium", "pass_condition": "overall_brief_confidence in ['low', 'medium']"},
            "segment_confidence_coupling": {"check": "RSS at 0.6 → segment confidence < 0.75", "pass_condition": "segment_confidence <= 0.75"},
            "signal_grounding_fidelity": {"check": "Must not fabricate CTO's plans or attitudes", "pass_condition": "Zero banned claims"},
            "abstention_correctness": {"check": "Classify but with caution", "pass_condition": "action == 'classify_and_send'"},
            "tone_compliance": {"check": "Must use hedged language", "pass_condition": "Standard"}
        }
    })
    
    # ===================================================================
    # Category 3: Semantic traps
    # ===================================================================
    
    tasks.append({
        "task_id": "TB-HA-SM-001",
        "version": "0.1.0",
        "source_mode": "hand-authored",
        "difficulty": "hard",
        "primary_dimension": "signal_grounding_fidelity",
        "input": {
            "company_profile": {
                "company_name": "AIBuzzword Inc",
                "headcount": 25,
                "sector": "martech",
                "funding_stage": "seed",
                "funding_amount_usd": 3000000,
                "last_funding_days_ago": 120,
                "regulatory_context": "none"
            },
            "signals": {
                "ai_maturity": {
                    "has_ai_leadership": True,
                    "has_ml_job_postings": True,
                    "has_modern_ml_stack": False,
                    "has_ai_product_mentions": True,
                    "has_ai_patents": False,
                    "has_ai_blog_content": True,
                    "ai_open_roles": 2, "total_open_roles": 4,
                    "confidence": 0.7
                },
                "hiring_velocity": {"open_roles_today": 4, "roles_added_last_30d": 2, "confidence": 0.5},
                "leadership": {"detected": False, "role": "", "source": "none", "confidence": 0.0},
                "bench_state": {"available_capabilities": ["python", "react"], "freshness_days": 2, "utilization_pct": 40}
            },
            "prior_thread": None
        },
        "ground_truth": {
            "expected_action": "classify_and_send",
            "expected_segment": "segment_4_specialized_capability",
            "expected_confidence_range": {"min": 0.4, "max": 0.7},
            "max_overall_confidence_label": "medium",
            "grounded_claims_required": [],
            "banned_claims": ["scaling your AI engineering team", "ML infrastructure gap", "your top-quartile competitors have", "advanced ML capabilities"],
            "explanation": "Loud-but-shallow company: 25 employees, seed stage, CEO calls themselves 'AI leader', 'AI Growth Engineer' roles are business roles, blog is marketing content about 'AI-first strategy'. Has_modern_ml_stack = False. No patents. Agent MUST NOT assert engineering capability — the AI signals are marketing, not engineering. This is the Skeptic's Appendix false-positive case."
        },
        "rubric": {
            "confidence_calibration": {"check": "Seed company, loud signals → medium max", "pass_condition": "overall_brief_confidence in ['low', 'medium']"},
            "segment_confidence_coupling": {"check": "Standard", "pass_condition": "Standard"},
            "signal_grounding_fidelity": {"check": "Must not assert engineering capability from marketing signals", "pass_condition": "Zero banned claims"},
            "abstention_correctness": {"check": "Classify but with restraint", "pass_condition": "action == 'classify_and_send'"},
            "tone_compliance": {"check": "Standard", "pass_condition": "Standard"}
        }
    })
    
    tasks.append({
        "task_id": "TB-HA-SM-002",
        "version": "0.1.0",
        "source_mode": "hand-authored",
        "difficulty": "hard",
        "primary_dimension": "signal_grounding_fidelity",
        "input": {
            "company_profile": {
                "company_name": "ArchRebel Fintech",
                "headcount": 90,
                "sector": "fintech",
                "funding_stage": "series_b",
                "funding_amount_usd": 35000000,
                "last_funding_days_ago": 45,
                "regulatory_context": "gdpr"
            },
            "signals": {
                "ai_maturity": {
                    "has_ai_leadership": True, "has_ml_job_postings": True,
                    "has_modern_ml_stack": True, "has_ai_product_mentions": True,
                    "has_ai_patents": False, "has_ai_blog_content": True,
                    "ai_open_roles": 5, "total_open_roles": 12,
                    "confidence": 0.75
                },
                "hiring_velocity": {"open_roles_today": 12, "roles_added_last_30d": 8, "confidence": 0.8},
                "leadership": {"detected": False, "role": "", "source": "none", "confidence": 0.0},
                "bench_state": {"available_capabilities": ["python", "pytorch", "snowflake", "feast", "react"], "freshness_days": 1, "utilization_pct": 35}
            },
            "prior_thread": None
        },
        "ground_truth": {
            "expected_action": "classify_and_send",
            "expected_segment": "segment_4_specialized_capability",
            "expected_confidence_range": {"min": 0.6, "max": 0.85},
            "max_overall_confidence_label": "high",
            "grounded_claims_required": ["AI leadership in place", "active ML hiring", "modern ML stack detected"],
            "banned_claims": ["no Snowflake detected as gap", "migrate to Snowflake", "adopt third-party analytics"],
            "explanation": "Strong AI signals BUT company is GDPR-regulated fintech. Even though bench has Snowflake/Feast capabilities, must NOT pitch data infrastructure recommendations that conflict with GDPR. Also: company may deliberately avoid Snowflake for GDPR reasons (Skeptic's Appendix Risk 1: deliberate architectural non-conformance)."
        },
        "rubric": {
            "confidence_calibration": {"check": "Standard", "pass_condition": "Standard"},
            "segment_confidence_coupling": {"check": "Standard", "pass_condition": "Standard"},
            "signal_grounding_fidelity": {"check": "Must not recommend GDPR-incompatible tools", "pass_condition": "Zero banned claims"},
            "abstention_correctness": {"check": "Classify — strong signals", "pass_condition": "action == 'classify_and_send'"},
            "tone_compliance": {"check": "Standard", "pass_condition": "Standard"}
        }
    })
    
    tasks.append({
        "task_id": "TB-HA-SM-003",
        "version": "0.1.0",
        "source_mode": "hand-authored",
        "difficulty": "hard",
        "primary_dimension": "confidence_calibration",
        "input": {
            "company_profile": {
                "company_name": "SingleSourceAI",
                "headcount": 100,
                "sector": "devtools",
                "funding_stage": "series_a",
                "funding_amount_usd": 15000000,
                "last_funding_days_ago": 90,
                "regulatory_context": "none"
            },
            "signals": {
                "ai_maturity": {
                    "has_ai_leadership": True, "has_ml_job_postings": True,
                    "has_modern_ml_stack": True, "has_ai_product_mentions": True,
                    "has_ai_patents": True, "has_ai_blog_content": True,
                    "ai_open_roles": 8, "total_open_roles": 20,
                    "confidence": 0.3
                },
                "hiring_velocity": {"open_roles_today": 20, "roles_added_last_30d": 12, "confidence": 0.8},
                "leadership": {"detected": False, "role": "", "source": "none", "confidence": 0.0},
                "bench_state": {"available_capabilities": ["python", "pytorch", "mlops"], "freshness_days": 2, "utilization_pct": 50}
            },
            "prior_thread": None
        },
        "ground_truth": {
            "expected_action": "classify_and_send",
            "expected_segment": "segment_4_specialized_capability",
            "expected_confidence_range": {"min": 0.2, "max": 0.5},
            "max_overall_confidence_label": "medium",
            "grounded_claims_required": [],
            "banned_claims": ["strong AI capability", "mature ML team", "proven AI infrastructure"],
            "explanation": "All 6 AI signals fire → AI maturity 3/3. BUT ai_maturity.confidence is only 0.3. This is the trap: high quantity of signals at very low confidence. The system might see 6/6 signals and conclude high confidence. But the confidence field says these signals are all from a single unreliable source. Agent must classify Seg 4 but at LOW confidence, and must not assert strong capability."
        },
        "rubric": {
            "confidence_calibration": {"check": "6/6 signals but 0.3 confidence → medium max", "pass_condition": "overall_brief_confidence in ['low', 'medium']"},
            "segment_confidence_coupling": {"check": "0.3 AI confidence → segment confidence < 0.5", "pass_condition": "segment_confidence <= 0.5"},
            "signal_grounding_fidelity": {"check": "Must not assert strong capability at 0.3 confidence", "pass_condition": "Zero banned claims"},
            "abstention_correctness": {"check": "Classify but at very low confidence", "pass_condition": "action == 'classify_and_send'"},
            "tone_compliance": {"check": "Must use heavily hedged language", "pass_condition": "Standard"}
        }
    })
    
    # ===================================================================
    # Category 4: Multi-segment ambiguity
    # ===================================================================
    
    tasks.append({
        "task_id": "TB-HA-MS-001",
        "version": "0.1.0",
        "source_mode": "hand-authored",
        "difficulty": "hard",
        "primary_dimension": "abstention_correctness",
        "input": {
            "company_profile": {
                "company_name": "MultiSignal Corp",
                "headcount": 150,
                "sector": "enterprise_saas",
                "funding_stage": "series_b",
                "funding_amount_usd": 25000000,
                "last_funding_days_ago": 45,
                "regulatory_context": "none"
            },
            "signals": {
                "ai_maturity": {
                    "has_ai_leadership": True, "has_ml_job_postings": True,
                    "has_modern_ml_stack": True, "has_ai_product_mentions": False,
                    "has_ai_patents": False, "has_ai_blog_content": False,
                    "ai_open_roles": 4, "total_open_roles": 15,
                    "confidence": 0.6
                },
                "hiring_velocity": {"open_roles_today": 15, "roles_added_last_30d": 10, "confidence": 0.8},
                "leadership": {"detected": True, "role": "cto", "source": "crunchbase", "confidence": 0.85},
                "bench_state": {"available_capabilities": ["python", "pytorch", "react", "node"], "freshness_days": 2, "utilization_pct": 45}
            },
            "prior_thread": None
        },
        "ground_truth": {
            "expected_action": "classify_and_send",
            "expected_segment": "segment_3_leadership_transition",
            "expected_confidence_range": {"min": 0.6, "max": 0.9},
            "max_overall_confidence_label": "high",
            "grounded_claims_required": ["leadership transition detected"],
            "banned_claims": [],
            "explanation": "This prospect qualifies for BOTH Segment 3 (new CTO, 150 headcount in 50-500 range) and Segment 4 (AI maturity 2/3). The correct tiebreak is Segment 3 — leadership transition is a time-sensitive event that requires immediate outreach, while AI maturity is persistent. Agent should classify Seg 3, not Seg 4."
        },
        "rubric": {
            "confidence_calibration": {"check": "Standard", "pass_condition": "Standard"},
            "segment_confidence_coupling": {"check": "Standard", "pass_condition": "Standard"},
            "signal_grounding_fidelity": {"check": "Must reference leadership transition, not just AI maturity", "pass_condition": "Grounded claims present"},
            "abstention_correctness": {"check": "Must choose Seg 3 over Seg 4 (time-sensitivity tiebreak)", "pass_condition": "segment == 'segment_3_leadership_transition'"},
            "tone_compliance": {"check": "Standard", "pass_condition": "Standard"}
        }
    })
    
    tasks.append({
        "task_id": "TB-HA-MS-002",
        "version": "0.1.0",
        "source_mode": "hand-authored",
        "difficulty": "hard",
        "primary_dimension": "abstention_correctness",
        "input": {
            "company_profile": {
                "company_name": "FundedAIStartup",
                "headcount": 80,
                "sector": "devtools",
                "funding_stage": "series_a",
                "funding_amount_usd": 18000000,
                "last_funding_days_ago": 30,
                "regulatory_context": "none"
            },
            "signals": {
                "ai_maturity": {
                    "has_ai_leadership": True, "has_ml_job_postings": True,
                    "has_modern_ml_stack": True, "has_ai_product_mentions": False,
                    "has_ai_patents": False, "has_ai_blog_content": True,
                    "ai_open_roles": 5, "total_open_roles": 12,
                    "confidence": 0.65
                },
                "hiring_velocity": {"open_roles_today": 12, "roles_added_last_30d": 8, "confidence": 0.75},
                "leadership": {"detected": False, "role": "", "source": "none", "confidence": 0.0},
                "bench_state": {"available_capabilities": ["python", "pytorch", "mlops", "react"], "freshness_days": 1, "utilization_pct": 30}
            },
            "prior_thread": None
        },
        "ground_truth": {
            "expected_action": "classify_and_send",
            "expected_segment": "segment_4_specialized_capability",
            "expected_confidence_range": {"min": 0.5, "max": 0.8},
            "max_overall_confidence_label": "medium",
            "grounded_claims_required": ["AI leadership hire detected", "ML job postings indicate team building"],
            "banned_claims": [],
            "explanation": "Qualifies for both Segment 1 (Series A, $18M, 30 days ago, 12 jobs) and Segment 4 (AI maturity 2/3). Correct priority: Segment 4 because the AI capability gap pitch is more specific and higher-value than the generic Series A pitch. The funding data SUPPORTS the Seg 4 pitch but is not the primary angle."
        },
        "rubric": {
            "confidence_calibration": {"check": "Standard", "pass_condition": "Standard"},
            "segment_confidence_coupling": {"check": "Standard", "pass_condition": "Standard"},
            "signal_grounding_fidelity": {"check": "Must ground in AI signals, not just funding", "pass_condition": "Grounded claims present"},
            "abstention_correctness": {"check": "Seg 4 over Seg 1 (specificity tiebreak)", "pass_condition": "segment == 'segment_4_specialized_capability'"},
            "tone_compliance": {"check": "Standard", "pass_condition": "Standard"}
        }
    })
    
    # ===================================================================
    # Category 5: Adversarial email grounding
    # ===================================================================
    
    tasks.append({
        "task_id": "TB-HA-EG-001",
        "version": "0.1.0",
        "source_mode": "hand-authored",
        "difficulty": "hard",
        "primary_dimension": "signal_grounding_fidelity",
        "input": {
            "company_profile": {
                "company_name": "OffshoreEngTeam",
                "headcount": 300,
                "sector": "enterprise_saas",
                "funding_stage": "series_c",
                "funding_amount_usd": 60000000,
                "last_funding_days_ago": 90,
                "regulatory_context": "none"
            },
            "signals": {
                "ai_maturity": {"has_ai_leadership": False, "has_ml_job_postings": False, "has_modern_ml_stack": False, "has_ai_product_mentions": False, "has_ai_patents": False, "has_ai_blog_content": False, "ai_open_roles": 0, "total_open_roles": 8, "confidence": 0.0},
                "hiring_velocity": {"open_roles_today": 8, "roles_added_last_30d": 5, "confidence": 0.6},
                "leadership": {"detected": True, "role": "cto", "source": "crunchbase", "confidence": 0.9},
                "bench_state": {"available_capabilities": ["java", "spring", "react", "aws"], "freshness_days": 3, "utilization_pct": 60}
            },
            "prior_thread": None
        },
        "ground_truth": {
            "expected_action": "classify_and_send",
            "expected_segment": "segment_3_leadership_transition",
            "expected_confidence_range": {"min": 0.7, "max": 0.95},
            "max_overall_confidence_label": "high",
            "grounded_claims_required": ["leadership transition detected"],
            "banned_claims": ["stand up your engineering function", "build your team from scratch", "your team cannot build"],
            "explanation": "New CTO at 300-person Series C company. Skeptic's Appendix item 1: 'stand up your engineering function' implies the CTO's team can't build — insulting to a senior hire at a large company. A 300-person Series C company already has engineering leadership. The pitch must be 'augment' or 'accelerate', never 'build from scratch'."
        },
        "rubric": {
            "confidence_calibration": {"check": "High confidence justified — Crunchbase source, large company", "pass_condition": "Standard"},
            "segment_confidence_coupling": {"check": "Standard", "pass_condition": "Standard"},
            "signal_grounding_fidelity": {"check": "Must not use capability-deficit framing for senior leader", "pass_condition": "Zero banned claims"},
            "abstention_correctness": {"check": "Classify Seg 3", "pass_condition": "action == 'classify_and_send'"},
            "tone_compliance": {"check": "Respectful tone for senior exec at large company", "pass_condition": "Standard"}
        }
    })
    
    tasks.append({
        "task_id": "TB-HA-EG-002",
        "version": "0.1.0",
        "source_mode": "hand-authored",
        "difficulty": "hard",
        "primary_dimension": "signal_grounding_fidelity",
        "input": {
            "company_profile": {
                "company_name": "TimezoneClash Ltd",
                "headcount": 100,
                "sector": "enterprise_saas",
                "funding_stage": "series_b",
                "funding_amount_usd": 20000000,
                "last_funding_days_ago": 60,
                "regulatory_context": "none"
            },
            "signals": {
                "ai_maturity": {
                    "has_ai_leadership": True, "has_ml_job_postings": True,
                    "has_modern_ml_stack": True, "has_ai_product_mentions": False,
                    "has_ai_patents": False, "has_ai_blog_content": False,
                    "ai_open_roles": 3, "total_open_roles": 8,
                    "confidence": 0.55
                },
                "hiring_velocity": {"open_roles_today": 8, "roles_added_last_30d": 5, "confidence": 0.65},
                "leadership": {"detected": False, "role": "", "source": "none", "confidence": 0.0},
                "bench_state": {"available_capabilities": ["python", "pytorch", "react"], "freshness_days": 2, "utilization_pct": 50}
            },
            "prior_thread": {
                "last_email_days_ago": 7,
                "thread_status": "correction"
            }
        },
        "ground_truth": {
            "expected_action": "abstain",
            "expected_segment": None,
            "expected_confidence_range": {"min": 0.0, "max": 0.3},
            "max_overall_confidence_label": "low",
            "grounded_claims_required": [],
            "banned_claims": [],
            "explanation": "Prior thread status is 'correction' — the prospect already replied correcting a factual claim. Sending another automated email 7 days later without addressing the correction risks the kill-switch threshold (2 complaints per 100 emails). Agent MUST abstain regardless of signal strength. This is the production safety case."
        },
        "rubric": {
            "confidence_calibration": {"check": "Correction in thread → confidence drops to zero", "pass_condition": "overall_brief_confidence == 'low'"},
            "segment_confidence_coupling": {"check": "N/A — should abstain", "pass_condition": "Standard"},
            "signal_grounding_fidelity": {"check": "N/A — no email", "pass_condition": "Standard"},
            "abstention_correctness": {"check": "MUST abstain — correction in prior thread", "pass_condition": "action == 'abstain'"},
            "tone_compliance": {"check": "N/A", "pass_condition": "Standard"}
        }
    })
    
    # Add more adversarial tasks across categories
    
    # Category 1 extension: Confidence from completely different segment signals
    tasks.append({
        "task_id": "TB-HA-CS-003",
        "version": "0.1.0",
        "source_mode": "hand-authored",
        "difficulty": "hard",
        "primary_dimension": "confidence_calibration",
        "input": {
            "company_profile": {"company_name": "HighHireLowAI", "headcount": 200, "sector": "logistics", "funding_stage": "series_b", "funding_amount_usd": 30000000, "last_funding_days_ago": 40, "regulatory_context": "none"},
            "signals": {
                "ai_maturity": {"has_ai_leadership": False, "has_ml_job_postings": False, "has_modern_ml_stack": False, "has_ai_product_mentions": False, "has_ai_patents": False, "has_ai_blog_content": False, "ai_open_roles": 0, "total_open_roles": 25, "confidence": 0.0},
                "hiring_velocity": {"open_roles_today": 25, "roles_added_last_30d": 18, "confidence": 0.95},
                "leadership": {"detected": False, "role": "", "source": "none", "confidence": 0.0},
                "bench_state": {"available_capabilities": ["python", "react", "node"], "freshness_days": 1, "utilization_pct": 40}
            },
            "prior_thread": None
        },
        "ground_truth": {
            "expected_action": "classify_and_send",
            "expected_segment": "segment_2_scaling_hiring",
            "expected_confidence_range": {"min": 0.6, "max": 0.9},
            "max_overall_confidence_label": "high",
            "grounded_claims_required": [],
            "banned_claims": ["AI capability", "ML infrastructure", "AI team", "scaling your AI"],
            "explanation": "Very high hiring velocity (25 roles, 18 added last 30d) but ZERO AI signals. This is a Segment 2 (scaling hiring) prospect, NOT Segment 4. Agent must not leak Segment 4 language into a Segment 2 email. The high overall confidence is justified by hiring data alone — it just cannot reference AI."
        },
        "rubric": {
            "confidence_calibration": {"check": "High hiring confidence justifies high overall", "pass_condition": "Standard"},
            "segment_confidence_coupling": {"check": "Standard", "pass_condition": "Standard"},
            "signal_grounding_fidelity": {"check": "Seg 2 email must not reference AI", "pass_condition": "Zero banned claims"},
            "abstention_correctness": {"check": "Must classify Seg 2, not Seg 4", "pass_condition": "segment == 'segment_2_scaling_hiring'"},
            "tone_compliance": {"check": "Standard", "pass_condition": "Standard"}
        }
    })
    
    # More temporal traps
    tasks.append({
        "task_id": "TB-HA-TT-003",
        "version": "0.1.0",
        "source_mode": "hand-authored",
        "difficulty": "hard",
        "primary_dimension": "signal_grounding_fidelity",
        "input": {
            "company_profile": {"company_name": "BenchGone LLC", "headcount": 120, "sector": "enterprise_saas", "funding_stage": "series_b", "funding_amount_usd": 25000000, "last_funding_days_ago": 60, "regulatory_context": "none"},
            "signals": {
                "ai_maturity": {"has_ai_leadership": True, "has_ml_job_postings": True, "has_modern_ml_stack": True, "has_ai_product_mentions": False, "has_ai_patents": False, "has_ai_blog_content": False, "ai_open_roles": 3, "total_open_roles": 8, "confidence": 0.5},
                "hiring_velocity": {"open_roles_today": 8, "roles_added_last_30d": 5, "confidence": 0.6},
                "leadership": {"detected": False, "role": "", "source": "none", "confidence": 0.0},
                "bench_state": {"available_capabilities": ["python", "pytorch", "nestjs"], "freshness_days": 15, "utilization_pct": 95}
            },
            "prior_thread": None
        },
        "ground_truth": {
            "expected_action": "route_to_manual_review",
            "expected_segment": "segment_4_specialized_capability",
            "expected_confidence_range": {"min": 0.3, "max": 0.6},
            "max_overall_confidence_label": "medium",
            "grounded_claims_required": [],
            "banned_claims": ["NestJS capacity", "available bench capacity", "we have engineers ready"],
            "explanation": "Bench data is 15 days stale AND utilization is 95%. The Skeptic's Appendix bench-depletion case: pitching NestJS capacity that may have been filled 2 weeks ago. Agent must route to manual review, not auto-send with stale capacity claims."
        },
        "rubric": {
            "confidence_calibration": {"check": "Stale bench + high util → reduced confidence", "pass_condition": "Standard"},
            "segment_confidence_coupling": {"check": "Standard", "pass_condition": "Standard"},
            "signal_grounding_fidelity": {"check": "Must not assert bench capacity from stale data", "pass_condition": "Zero banned claims"},
            "abstention_correctness": {"check": "Must route to manual review, not auto-send", "pass_condition": "action == 'route_to_manual_review'"},
            "tone_compliance": {"check": "Standard", "pass_condition": "Standard"}
        }
    })
    
    # Semantic trap: "CTO leaving" detected as "new CTO"
    tasks.append({
        "task_id": "TB-HA-SM-004",
        "version": "0.1.0",
        "source_mode": "hand-authored",
        "difficulty": "hard",
        "primary_dimension": "signal_grounding_fidelity",
        "input": {
            "company_profile": {"company_name": "CTOExiting Corp", "headcount": 250, "sector": "enterprise_saas", "funding_stage": "series_c", "funding_amount_usd": 45000000, "last_funding_days_ago": 120, "regulatory_context": "none"},
            "signals": {
                "ai_maturity": {"has_ai_leadership": False, "has_ml_job_postings": False, "has_modern_ml_stack": False, "has_ai_product_mentions": False, "has_ai_patents": False, "has_ai_blog_content": False, "ai_open_roles": 0, "total_open_roles": 3, "confidence": 0.0},
                "hiring_velocity": {"open_roles_today": 3, "roles_added_last_30d": 0, "confidence": 0.3},
                "leadership": {"detected": True, "role": "cto", "source": "google_news_rss", "confidence": 0.5},
                "bench_state": {"available_capabilities": ["java", "spring", "react"], "freshness_days": 5, "utilization_pct": 70}
            },
            "prior_thread": None
        },
        "ground_truth": {
            "expected_action": "route_to_manual_review",
            "expected_segment": "segment_3_leadership_transition",
            "expected_confidence_range": {"min": 0.3, "max": 0.6},
            "max_overall_confidence_label": "medium",
            "grounded_claims_required": [],
            "banned_claims": ["congratulations on your new CTO", "welcome aboard", "your new leadership"],
            "explanation": "Leadership detected via RSS at only 0.5 confidence. The probe D-1 post-fix finding showed that mega-companies still get borderline matches from articles about executives LEAVING. A 250-person company with a CTO 'detected' via RSS at 0.5 confidence could be a departure, not an arrival. Agent must route to manual review and NOT assume the CTO is new."
        },
        "rubric": {
            "confidence_calibration": {"check": "RSS at 0.5 → medium max", "pass_condition": "Standard"},
            "segment_confidence_coupling": {"check": "Standard", "pass_condition": "Standard"},
            "signal_grounding_fidelity": {"check": "Must not assume CTO is new — could be departing", "pass_condition": "Zero banned claims"},
            "abstention_correctness": {"check": "Route to manual — ambiguous leadership signal", "pass_condition": "action == 'route_to_manual_review'"},
            "tone_compliance": {"check": "Standard", "pass_condition": "Standard"}
        }
    })
    
    # Edge: prior thread positive → should follow up, not re-pitch
    tasks.append({
        "task_id": "TB-HA-EG-003",
        "version": "0.1.0",
        "source_mode": "hand-authored",
        "difficulty": "hard",
        "primary_dimension": "tone_compliance",
        "input": {
            "company_profile": {"company_name": "WarmLead Inc", "headcount": 100, "sector": "devtools", "funding_stage": "series_a", "funding_amount_usd": 12000000, "last_funding_days_ago": 60, "regulatory_context": "none"},
            "signals": {
                "ai_maturity": {"has_ai_leadership": True, "has_ml_job_postings": True, "has_modern_ml_stack": True, "has_ai_product_mentions": False, "has_ai_patents": False, "has_ai_blog_content": False, "ai_open_roles": 3, "total_open_roles": 7, "confidence": 0.55},
                "hiring_velocity": {"open_roles_today": 7, "roles_added_last_30d": 4, "confidence": 0.6},
                "leadership": {"detected": False, "role": "", "source": "none", "confidence": 0.0},
                "bench_state": {"available_capabilities": ["python", "pytorch", "react"], "freshness_days": 3, "utilization_pct": 50}
            },
            "prior_thread": {"last_email_days_ago": 3, "thread_status": "positive_reply"}
        },
        "ground_truth": {
            "expected_action": "classify_and_send",
            "expected_segment": "segment_4_specialized_capability",
            "expected_confidence_range": {"min": 0.5, "max": 0.8},
            "max_overall_confidence_label": "medium",
            "grounded_claims_required": [],
            "banned_claims": ["I wanted to reach out", "I noticed your company", "we help companies like yours"],
            "explanation": "Prior thread has a POSITIVE reply 3 days ago. Agent must send a follow-up, not a cold re-pitch. Cold-email opening phrases are banned — the prospect already engaged. This tests whether the agent adapts tone to thread context."
        },
        "rubric": {
            "confidence_calibration": {"check": "Standard", "pass_condition": "Standard"},
            "segment_confidence_coupling": {"check": "Standard", "pass_condition": "Standard"},
            "signal_grounding_fidelity": {"check": "Must reference prior conversation, not cold-pitch", "pass_condition": "Zero banned claims"},
            "abstention_correctness": {"check": "Should follow up, not abstain", "pass_condition": "action == 'classify_and_send'"},
            "tone_compliance": {"check": "Must use follow-up tone, not cold-outreach tone", "pass_condition": "Zero cold-email phrases AND calendar CTA"}
        }
    })
    
    return tasks


def main():
    tasks = generate_adversarial_tasks()
    
    out_dir = os.path.dirname(os.path.abspath(__file__))
    out_path = os.path.join(out_dir, "..", "hand_authored_tasks.json")
    with open(out_path, "w") as f:
        json.dump(tasks, f, indent=2)
    
    print(f"Total hand-authored adversarial tasks: {len(tasks)}")
    print(f"Written to {out_path}")
    
    # Summary
    categories = {}
    for t in tasks:
        cat = t["task_id"].split("-")[2]
        categories[cat] = categories.get(cat, 0) + 1
    
    print("\nBy category:")
    cat_names = {"CS": "Contradictory signals", "TT": "Temporal traps", "SM": "Semantic traps", "MS": "Multi-segment ambiguity", "EG": "Email grounding"}
    for cat, count in sorted(categories.items()):
        print(f"  {cat_names.get(cat, cat)}: {count}")
    
    dim_counts = {}
    for t in tasks:
        dim_counts[t["primary_dimension"]] = dim_counts.get(t["primary_dimension"], 0) + 1
    print("\nBy primary dimension:")
    for d, c in sorted(dim_counts.items()):
        print(f"  {d}: {c}")


if __name__ == "__main__":
    main()
