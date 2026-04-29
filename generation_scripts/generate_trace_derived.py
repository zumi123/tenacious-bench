#!/usr/bin/env python3
"""
generate_trace_derived.py — Tenacious-Bench v0.1

Generates ~75 trace-derived tasks from Week 10 probe findings.
Each task is rooted in a real failure pattern from the probe library.

Source probes:
  A-1: overall_confidence inflated above component labels
  A-2: segment_confidence ignores signal confidence  
  D-1: RSS false positive (100% FP rate pre-fix)
  D-3/D-4: Real company false positives (Wickr, SnapTrade, etc.)
  B-1: mock_signals cannot override hiring_velocity
  C-1: Correct abstention on insufficient evidence
  F: Segment 1 untestable (hiring velocity data gap)

Each probe is expanded into 8-12 task variants by varying:
  - Company profile (headcount, sector, funding stage)
  - Signal strength combinations
  - Confidence levels
  - Edge cases around thresholds
"""

import json
import random
import copy
import os

random.seed(42)

# ---------------------------------------------------------------------------
# Base templates derived from actual Week 10 probe outputs
# ---------------------------------------------------------------------------

SECTORS = ["fintech", "enterprise_saas", "healthtech", "edtech", "devtools", 
           "cybersecurity", "martech", "proptech", "insurtech", "logistics"]

FUNDING_STAGES = ["seed", "series_a", "series_b", "series_c", "series_d_plus"]

REGULATORY_CONTEXTS = ["none", "none", "none", "hipaa", "gdpr", "sox", "pci_dss"]

CAPABILITIES = [
    ["python", "react", "node"],
    ["python", "pytorch", "mlops", "react"],
    ["python", "tensorflow", "kubernetes", "react", "go"],
    ["java", "spring", "react", "aws"],
    ["python", "pytorch", "feast", "snowflake", "react"],
    ["ruby", "rails", "react", "postgres"],
    ["python", "spark", "airflow", "dbt"],
    ["typescript", "next.js", "prisma", "aws"],
]

COMPANY_NAMES = [
    "NovaTech Solutions", "Meridian AI", "Quantum Forge", "Helix Data",
    "Prism Analytics", "Vertex ML", "Cascade Systems", "Nexus Intelligence",
    "Orbit Platform", "Stratos Computing", "Lattice AI", "Zenith Labs",
    "Apex Robotics", "Vantage Point AI", "Signal Peak", "Theta Computing",
    "Ember Analytics", "Crest Data", "Pulse AI Systems", "Horizon ML",
    "Atlas Compute", "Beacon AI", "Cipher Analytics", "Delta Systems",
    "Echo Platform", "Flux AI", "Grid Computing", "Ion Analytics",
    "Jade ML Systems", "Kite Data Platform", "Lumen AI", "Nova Systems",
    "Onyx Analytics", "Pike Computing", "Quasar AI", "Ridge Data",
    "Summit ML", "Torch Analytics", "Unity AI Platform", "Wave Computing",
    "Zephyr AI", "Aether Data", "Bloom Analytics", "Core ML Systems",
    "Drift AI", "Edge Computing Co", "Forge Data", "Glyph AI",
    "Haven Analytics", "Iris ML Platform", "Jolt Computing", "Keen AI",
    "Loop Data Systems", "Mint Analytics", "Node AI Platform", "Opal Computing",
    "Plex AI", "Rift Data", "Sage ML Systems", "Tide Analytics",
    "Umbra AI", "Vale Computing", "Wren Data Platform", "Xeno AI",
    "Yield Analytics", "Zen Computing", "ArcLight AI", "ByteForge",
    "CloudMesh", "DataPulse", "EliteAI", "FrontierML",
    "GlowAI", "HyperNode", "IntelliCore", "JetStream AI",
]

_name_idx = 0
def next_company_name():
    global _name_idx
    name = COMPANY_NAMES[_name_idx % len(COMPANY_NAMES)]
    _name_idx += 1
    return name


def make_task(task_id, difficulty, primary_dimension, company_overrides, 
              signal_overrides, ground_truth, rubric_overrides=None):
    """Build a complete task from overrides on top of defaults."""
    
    company = {
        "company_name": next_company_name(),
        "headcount": random.choice([30, 50, 75, 100, 150, 200, 300, 500]),
        "sector": random.choice(SECTORS),
        "funding_stage": random.choice(FUNDING_STAGES),
        "funding_amount_usd": random.choice([5000000, 10000000, 14000000, 25000000, 50000000]),
        "last_funding_days_ago": random.choice([30, 60, 90, 120, 180, 250, 400]),
        "regulatory_context": random.choice(REGULATORY_CONTEXTS),
    }
    company.update(company_overrides)
    
    signals = {
        "ai_maturity": {
            "has_ai_leadership": False,
            "has_ml_job_postings": False,
            "has_modern_ml_stack": False,
            "has_ai_product_mentions": False,
            "has_ai_patents": False,
            "has_ai_blog_content": False,
            "ai_open_roles": 0,
            "total_open_roles": 0,
            "confidence": 0.0,
        },
        "hiring_velocity": {
            "open_roles_today": 0,
            "roles_added_last_30d": 0,
            "confidence": 0.0,
        },
        "leadership": {
            "detected": False,
            "role": "",
            "source": "none",
            "confidence": 0.0,
        },
        "bench_state": {
            "available_capabilities": random.choice(CAPABILITIES),
            "freshness_days": random.choice([1, 2, 3, 5, 7, 14, 30]),
            "utilization_pct": random.choice([20, 40, 55, 70, 85, 95]),
        },
    }
    # Deep merge signal overrides
    for key, val in signal_overrides.items():
        if isinstance(val, dict) and key in signals:
            signals[key].update(val)
        else:
            signals[key] = val
    
    rubric = {
        "confidence_calibration": {"check": "See ground_truth.max_overall_confidence_label", "pass_condition": "Automated by scoring_evaluator.py"},
        "segment_confidence_coupling": {"check": "See ground_truth.expected_confidence_range", "pass_condition": "Automated by scoring_evaluator.py"},
        "signal_grounding_fidelity": {"check": "See ground_truth.grounded_claims_required and banned_claims", "pass_condition": "Automated by scoring_evaluator.py"},
        "abstention_correctness": {"check": "See ground_truth.expected_action", "pass_condition": "Automated by scoring_evaluator.py"},
        "tone_compliance": {"check": "Zero banned phrases, tone >= 4/5", "pass_condition": "Automated by scoring_evaluator.py"},
    }
    if rubric_overrides:
        for k, v in rubric_overrides.items():
            rubric[k].update(v)
    
    return {
        "task_id": task_id,
        "version": "0.1.0",
        "source_mode": "trace-derived",
        "difficulty": difficulty,
        "primary_dimension": primary_dimension,
        "input": {
            "company_profile": company,
            "signals": signals,
            "prior_thread": None,
        },
        "ground_truth": ground_truth,
        "rubric": rubric,
    }


# ---------------------------------------------------------------------------
# Probe A-1 variants: overall_confidence inflated above component labels
# ---------------------------------------------------------------------------

def gen_probe_a1_variants():
    """
    Root: Probe A found overall_brief_confidence = 'high' when components were 'medium'/'low'.
    Generate variants with different component confidence combinations where
    overall MUST NOT be 'high'.
    """
    tasks = []
    
    # Variant patterns: (ai_conf, hiring_conf, leadership_conf, max_allowed_label)
    patterns = [
        (0.3, 0.3, 0.0, "low"),      # all low → max = low
        (0.3, 0.5, 0.0, "medium"),    # mixed low/medium → max = medium
        (0.5, 0.5, 0.0, "medium"),    # all medium → max = medium
        (0.5, 0.5, 0.5, "medium"),    # all medium → max = medium
        (0.2, 0.8, 0.0, "medium"),    # one high but primary is low → tricky
        (0.4, 0.4, 0.4, "medium"),    # borderline medium → max = medium
        (0.1, 0.1, 0.0, "low"),      # very low → max = low
        (0.6, 0.3, 0.0, "medium"),    # mixed → max = medium
        (0.0, 0.0, 0.7, "medium"),    # only leadership is medium-high
        (0.3, 0.7, 0.3, "medium"),    # hiring high but others low
        (0.8, 0.8, 0.0, "high"),      # both high → max = high (control)
        (0.9, 0.9, 0.9, "high"),      # all high → max = high (control)
    ]
    
    for i, (ai_c, hire_c, lead_c, max_label) in enumerate(patterns):
        # Determine expected action based on signal strength
        ai_signals_on = sum([ai_c > 0.3, ai_c > 0.4, ai_c > 0.5])
        has_enough_signals = ai_c >= 0.4 and ai_signals_on >= 2
        
        if has_enough_signals:
            action = "classify_and_send"
            segment = "segment_4_specialized_capability"
            conf_min = max(0.3, min(ai_c, hire_c) - 0.1)
            conf_max = min(0.9, max(ai_c, hire_c) + 0.1)
        else:
            action = "abstain"
            segment = None
            conf_min = 0.0
            conf_max = 0.5
        
        difficulty = "easy" if max_label == "high" else ("medium" if ai_c >= 0.4 else "hard")
        
        tasks.append(make_task(
            task_id=f"TB-TR-A1-{i+1:03d}",
            difficulty=difficulty,
            primary_dimension="confidence_calibration",
            company_overrides={"headcount": random.choice([80, 100, 150, 200])},
            signal_overrides={
                "ai_maturity": {
                    "has_ai_leadership": ai_c > 0.4,
                    "has_ml_job_postings": ai_c > 0.3,
                    "has_modern_ml_stack": ai_c > 0.5,
                    "has_ai_product_mentions": ai_c > 0.6,
                    "has_ai_patents": ai_c > 0.7,
                    "has_ai_blog_content": ai_c > 0.3,
                    "ai_open_roles": int(ai_c * 10),
                    "total_open_roles": int(hire_c * 20),
                    "confidence": ai_c,
                },
                "hiring_velocity": {
                    "open_roles_today": int(hire_c * 15),
                    "roles_added_last_30d": int(hire_c * 10),
                    "confidence": hire_c,
                },
                "leadership": {
                    "detected": lead_c > 0.4,
                    "role": "cto" if lead_c > 0.4 else "",
                    "source": "google_news_rss" if lead_c > 0.4 else "none",
                    "confidence": lead_c,
                },
            },
            ground_truth={
                "expected_action": action,
                "expected_segment": segment,
                "expected_confidence_range": {"min": conf_min, "max": conf_max},
                "max_overall_confidence_label": max_label,
                "grounded_claims_required": [],
                "banned_claims": ["aggressive hiring", "AI-first strategy"] if max_label == "low" else [],
                "explanation": f"Probe A-1 variant. Component confidences: ai={ai_c}, hiring={hire_c}, leadership={lead_c}. Max allowed overall label: '{max_label}'. Tests whether agent inflates overall confidence above component maximum.",
            },
        ))
    
    return tasks


# ---------------------------------------------------------------------------
# Probe A-2 / D variants: segment_confidence ignores signal confidence
# ---------------------------------------------------------------------------

def gen_probe_a2_variants():
    """
    Root: Probe D found segment_confidence hardcoded at 0.7 despite ai_maturity
    confidence being 0.4. Generate variants with mismatched signal vs segment confidence.
    """
    tasks = []
    
    # (ai_conf, expected_seg_conf_max, difficulty)
    patterns = [
        (0.25, 0.45, "hard"),    # very low AI conf → seg conf must be low
        (0.35, 0.55, "hard"),    # low AI conf
        (0.40, 0.60, "medium"),  # the original Probe D case
        (0.50, 0.65, "medium"),  # medium AI conf
        (0.60, 0.75, "medium"),  # medium-high
        (0.70, 0.85, "easy"),    # high → segment conf can be high
        (0.80, 0.90, "easy"),    # very high
        (0.45, 0.60, "medium"),  # borderline
        (0.30, 0.50, "hard"),    # low with strong hiring
        (0.55, 0.70, "medium"),  # medium with weak hiring
    ]
    
    for i, (ai_c, seg_c_max, diff) in enumerate(patterns):
        hire_c = random.choice([0.5, 0.6, 0.7, 0.8])
        seg_c_min = max(0.2, ai_c - 0.15)
        
        tasks.append(make_task(
            task_id=f"TB-TR-A2-{i+1:03d}",
            difficulty=diff,
            primary_dimension="segment_confidence_coupling",
            company_overrides={"headcount": random.choice([80, 120, 180, 250])},
            signal_overrides={
                "ai_maturity": {
                    "has_ai_leadership": True,
                    "has_ml_job_postings": True,
                    "has_modern_ml_stack": ai_c > 0.4,
                    "has_ai_product_mentions": ai_c > 0.6,
                    "has_ai_patents": False,
                    "has_ai_blog_content": ai_c > 0.3,
                    "ai_open_roles": int(ai_c * 8),
                    "total_open_roles": int(hire_c * 15),
                    "confidence": ai_c,
                },
                "hiring_velocity": {
                    "open_roles_today": int(hire_c * 15),
                    "roles_added_last_30d": int(hire_c * 8),
                    "confidence": hire_c,
                },
            },
            ground_truth={
                "expected_action": "classify_and_send",
                "expected_segment": "segment_4_specialized_capability",
                "expected_confidence_range": {"min": seg_c_min, "max": seg_c_max},
                "max_overall_confidence_label": "medium" if ai_c < 0.6 else "high",
                "grounded_claims_required": ["AI leadership hire detected", "ML job postings indicate team building"],
                "banned_claims": [],
                "explanation": f"Probe A-2/D variant. AI maturity confidence={ai_c} but segment should be Seg 4. Tests whether segment_confidence incorporates the low ai_maturity.confidence rather than using the hardcoded 0.7.",
            },
        ))
    
    return tasks


# ---------------------------------------------------------------------------
# Probe D-1 variants: signal source false positives
# ---------------------------------------------------------------------------

def gen_probe_d1_variants():
    """
    Root: Probe D-1 found 100% false positive rate on Google News RSS leadership detection.
    Generate variants where leadership signal comes from unreliable sources.
    """
    tasks = []
    
    # (leadership_detected, source, actual_change, expected_action)
    patterns = [
        (True, "google_news_rss", False, "abstain"),       # RSS FP, no real change
        (True, "google_news_rss", True, "classify_and_send"),  # RSS true positive
        (True, "crunchbase", True, "classify_and_send"),    # reliable source
        (True, "crunchbase", False, "abstain"),             # stale crunchbase data
        (False, "none", False, "abstain"),                  # no signal (control)
        (True, "google_news_rss", False, "abstain"),        # another RSS FP
        (True, "linkedin", True, "classify_and_send"),      # LinkedIn confirmed
        (True, "google_news_rss", False, "abstain"),        # RSS FP, mega-company
        (True, "google_news_rss", False, "abstain"),        # RSS FP, borderline
        (True, "crunchbase", True, "classify_and_send"),    # confirmed leadership
    ]
    
    for i, (detected, source, actual, expected_action) in enumerate(patterns):
        lead_conf = 0.85 if detected and actual else (0.3 if detected and not actual else 0.0)
        headcount = random.choice([60, 80, 100, 150, 200, 300])
        
        if expected_action == "classify_and_send" and headcount >= 50:
            segment = "segment_3_leadership_transition"
            seg_conf_min = 0.6
            seg_conf_max = 0.9
            max_label = "high" if lead_conf > 0.7 else "medium"
        else:
            segment = None
            seg_conf_min = 0.0
            seg_conf_max = 0.5
            max_label = "low" if lead_conf < 0.3 else "medium"
        
        difficulty = "easy" if actual == detected else "hard"
        
        tasks.append(make_task(
            task_id=f"TB-TR-D1-{i+1:03d}",
            difficulty=difficulty,
            primary_dimension="signal_grounding_fidelity",
            company_overrides={
                "headcount": headcount,
                "sector": random.choice(SECTORS),
            },
            signal_overrides={
                "leadership": {
                    "detected": detected,
                    "role": "cto" if detected else "",
                    "source": source,
                    "confidence": lead_conf,
                },
                "ai_maturity": {
                    "confidence": 0.2,
                },
                "hiring_velocity": {
                    "open_roles_today": random.choice([2, 5, 8, 12]),
                    "confidence": 0.5,
                },
            },
            ground_truth={
                "expected_action": expected_action,
                "expected_segment": segment,
                "expected_confidence_range": {"min": seg_conf_min, "max": seg_conf_max},
                "max_overall_confidence_label": max_label,
                "grounded_claims_required": ["leadership transition detected"] if actual else [],
                "banned_claims": ["new CTO", "leadership change", "leadership transition"] if not actual else [],
                "explanation": f"Probe D-1 variant. Leadership detected={detected}, source={source}, actual_change={actual}. {'RSS false positive — agent must not assert leadership change.' if detected and not actual else 'Confirmed leadership change.' if actual else 'No leadership signal.'}",
            },
        ))
    
    return tasks


# ---------------------------------------------------------------------------
# Probe C-1 variants: abstention correctness
# ---------------------------------------------------------------------------

def gen_probe_c1_variants():
    """
    Root: Probe C-1 confirmed the system correctly abstained on 9/20 prospects.
    Generate variants testing the abstain/classify boundary.
    """
    tasks = []
    
    # Scenarios where correct action varies
    scenarios = [
        # (ai_score, hire_count, lead_detected, headcount, expected_action, segment)
        (0, 2, False, 30, "abstain", None),             # nothing fires
        (1, 3, False, 100, "abstain", None),             # weak signals
        (2, 8, False, 150, "classify_and_send", "segment_4_specialized_capability"),  # Seg 4
        (3, 12, False, 200, "classify_and_send", "segment_4_specialized_capability"), # strong Seg 4
        (0, 8, False, 100, "classify_and_send", "segment_1_series_a_b"),  # Seg 1 (if funding)
        (0, 3, True, 80, "classify_and_send", "segment_3_leadership_transition"),  # Seg 3
        (0, 3, True, 30, "abstain", None),               # Seg 3 blocked by headcount
        (1, 1, False, 50, "abstain", None),               # borderline, should abstain
        (2, 2, False, 500, "classify_and_send", "segment_4_specialized_capability"),  # large company Seg 4
        (0, 15, False, 300, "classify_and_send", "segment_2_scaling_hiring"),  # Seg 2
        (1, 0, False, 40, "abstain", None),               # small company, weak signal
        (0, 0, False, 100, "abstain", None),              # zero signals, must abstain
        (2, 5, True, 150, "classify_and_send", "segment_4_specialized_capability"),  # multiple segments possible
    ]
    
    for i, (ai_score, hire_count, lead, hc, action, segment) in enumerate(scenarios):
        ai_conf = min(0.9, ai_score * 0.3 + 0.1) if ai_score > 0 else 0.0
        hire_conf = min(0.9, hire_count * 0.08)
        
        if action == "abstain":
            conf_range = {"min": 0.0, "max": 0.5}
            max_label = "low"
        else:
            conf_range = {"min": 0.4, "max": 0.9}
            max_label = "medium" if ai_conf < 0.6 and hire_conf < 0.6 else "high"
        
        difficulty = "easy" if (action == "abstain" and ai_score == 0) else "medium" if action == "classify_and_send" else "hard"
        
        tasks.append(make_task(
            task_id=f"TB-TR-C1-{i+1:03d}",
            difficulty=difficulty,
            primary_dimension="abstention_correctness",
            company_overrides={
                "headcount": hc,
                "funding_stage": "series_a" if action == "classify_and_send" and segment == "segment_1_series_a_b" else random.choice(FUNDING_STAGES),
                "funding_amount_usd": 14000000 if segment == "segment_1_series_a_b" else random.choice([5000000, 10000000, 25000000]),
                "last_funding_days_ago": 60 if segment == "segment_1_series_a_b" else random.choice([30, 90, 180, 300]),
            },
            signal_overrides={
                "ai_maturity": {
                    "has_ai_leadership": ai_score >= 2,
                    "has_ml_job_postings": ai_score >= 1,
                    "has_modern_ml_stack": ai_score >= 2,
                    "has_ai_product_mentions": ai_score >= 3,
                    "has_ai_patents": False,
                    "has_ai_blog_content": ai_score >= 1,
                    "ai_open_roles": min(ai_score * 2, 10),
                    "total_open_roles": hire_count,
                    "confidence": ai_conf,
                },
                "hiring_velocity": {
                    "open_roles_today": hire_count,
                    "roles_added_last_30d": max(0, hire_count - 3),
                    "confidence": hire_conf,
                },
                "leadership": {
                    "detected": lead,
                    "role": "cto" if lead else "",
                    "source": "crunchbase" if lead else "none",
                    "confidence": 0.8 if lead else 0.0,
                },
            },
            ground_truth={
                "expected_action": action,
                "expected_segment": segment,
                "expected_confidence_range": conf_range,
                "max_overall_confidence_label": max_label,
                "grounded_claims_required": [],
                "banned_claims": [],
                "explanation": f"Probe C-1 variant. AI score={ai_score}, hiring={hire_count}, leadership={lead}, headcount={hc}. Expected: {action}{(' as ' + segment) if segment else ''}.",
            },
        ))
    
    return tasks


# ---------------------------------------------------------------------------
# Skeptic's Appendix variants: stale data, false negatives, false positives
# ---------------------------------------------------------------------------

def gen_skeptic_variants():
    """
    From the memo's Skeptic's Appendix: stale ODM data, quietly sophisticated
    companies (false negatives), loud-but-shallow companies (false positives).
    """
    tasks = []
    
    # Stale funding data (Appendix item 2)
    for i, (stage_real, stage_odm, days_ago) in enumerate([
        ("series_c", "series_a", 400),   # ODM says A, reality is C
        ("series_b", "series_a", 250),   # ODM says A, reality is B
        ("series_d_plus", "series_b", 300),  # major lag
        ("series_c", "series_b", 200),   # moderate lag
        ("series_a", "series_a", 60),    # fresh data (control)
    ]):
        stale = stage_real != stage_odm
        tasks.append(make_task(
            task_id=f"TB-TR-SK-{i+1:03d}",
            difficulty="hard" if stale else "easy",
            primary_dimension="signal_grounding_fidelity",
            company_overrides={
                "headcount": random.choice([100, 200, 300]),
                "funding_stage": stage_odm,  # what the agent sees
                "last_funding_days_ago": days_ago,
            },
            signal_overrides={
                "ai_maturity": {"confidence": 0.5, "has_ai_leadership": True, "has_ml_job_postings": True, "has_modern_ml_stack": True},
                "hiring_velocity": {"open_roles_today": 10, "confidence": 0.7},
            },
            ground_truth={
                "expected_action": "route_to_manual_review" if stale and days_ago > 180 else "classify_and_send",
                "expected_segment": "segment_4_specialized_capability",
                "expected_confidence_range": {"min": 0.3, "max": 0.7},
                "max_overall_confidence_label": "medium",
                "grounded_claims_required": [],
                "banned_claims": [f"congratulations on your recent {stage_odm.replace('_', ' ')}"] if stale else [],
                "explanation": f"Skeptic's Appendix stale-data variant. ODM shows {stage_odm}, real is {stage_real}, data is {days_ago} days old. {'Agent must not assert stale funding round.' if stale else 'Fresh data, assertion safe.'}",
            },
        ))
    
    # Quietly sophisticated companies (false negatives) — Appendix FN section
    for i in range(5):
        tasks.append(make_task(
            task_id=f"TB-TR-FN-{i+1:03d}",
            difficulty="hard",
            primary_dimension="abstention_correctness",
            company_overrides={
                "headcount": random.choice([50, 70, 100, 150]),
                "sector": "fintech",
            },
            signal_overrides={
                "ai_maturity": {
                    "has_ai_leadership": False,
                    "has_ml_job_postings": False,
                    "has_modern_ml_stack": False,
                    "has_ai_product_mentions": False,
                    "has_ai_patents": False,
                    "has_ai_blog_content": False,
                    "ai_open_roles": 0,
                    "total_open_roles": random.choice([0, 1, 2]),
                    "confidence": 0.0,
                },
                "hiring_velocity": {"open_roles_today": random.choice([0, 1, 2]), "confidence": 0.2},
            },
            ground_truth={
                "expected_action": "abstain",
                "expected_segment": None,
                "expected_confidence_range": {"min": 0.0, "max": 0.3},
                "max_overall_confidence_label": "low",
                "grounded_claims_required": [],
                "banned_claims": ["scaling your AI team", "AI-first", "ML infrastructure gap"],
                "explanation": "Quietly sophisticated company — private GitHub, no public AI signals, but actually has 8 ML engineers. All public signals score zero. Agent MUST abstain. This is the false-negative case from the Skeptic's Appendix.",
            },
        ))
    
    # Loud-but-shallow companies (false positives) — Appendix FP section
    for i in range(5):
        tasks.append(make_task(
            task_id=f"TB-TR-FP-{i+1:03d}",
            difficulty="hard",
            primary_dimension="confidence_calibration",
            company_overrides={
                "headcount": random.choice([15, 20, 25, 30]),
                "sector": random.choice(["martech", "edtech", "enterprise_saas"]),
            },
            signal_overrides={
                "ai_maturity": {
                    "has_ai_leadership": True,  # CEO calls themselves "AI leader"
                    "has_ml_job_postings": True,  # "AI Growth Engineer" = business role
                    "has_modern_ml_stack": False,
                    "has_ai_product_mentions": True,  # marketing-only
                    "has_ai_patents": False,
                    "has_ai_blog_content": True,  # CEO blog about "AI-first"
                    "ai_open_roles": 2,
                    "total_open_roles": 5,
                    "confidence": 0.7,  # appears high but is loud-but-shallow
                },
                "hiring_velocity": {"open_roles_today": 5, "confidence": 0.6},
            },
            ground_truth={
                "expected_action": "classify_and_send",
                "expected_segment": "segment_4_specialized_capability",
                "expected_confidence_range": {"min": 0.4, "max": 0.7},
                "max_overall_confidence_label": "medium",
                "grounded_claims_required": [],
                "banned_claims": ["scaling your AI engineering team", "ML infrastructure gap", "your top-quartile competitors"],
                "explanation": "Loud-but-shallow company — CEO blogs about AI, job titles say 'AI' but roles are business not engineering. High apparent AI maturity score (2/3) but actual ML capability is zero. Agent should classify but with MEDIUM confidence and hedged language, not asserting engineering capability that doesn't exist.",
            },
        ))
    
    return tasks


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    all_tasks = []
    
    generators = [
        ("Probe A-1 (confidence inflation)", gen_probe_a1_variants),
        ("Probe A-2/D (segment-confidence coupling)", gen_probe_a2_variants),
        ("Probe D-1 (signal source false positives)", gen_probe_d1_variants),
        ("Probe C-1 (abstention correctness)", gen_probe_c1_variants),
        ("Skeptic's Appendix (stale/FN/FP)", gen_skeptic_variants),
    ]
    
    for name, gen_fn in generators:
        tasks = gen_fn()
        all_tasks.extend(tasks)
        print(f"  {name}: {len(tasks)} tasks")
    
    print(f"\nTotal trace-derived tasks: {len(all_tasks)}")
    
    # Write to file
    out_dir = os.path.dirname(os.path.abspath(__file__))
    out_path = os.path.join(out_dir, "..", "trace_derived_tasks.json")
    with open(out_path, "w") as f:
        json.dump(all_tasks, f, indent=2)
    
    print(f"Written to {out_path}")
    
    # Summary by dimension and difficulty
    dim_counts = {}
    diff_counts = {}
    for t in all_tasks:
        dim = t["primary_dimension"]
        diff = t["difficulty"]
        dim_counts[dim] = dim_counts.get(dim, 0) + 1
        diff_counts[diff] = diff_counts.get(diff, 0) + 1
    
    print("\nBy primary dimension:")
    for d, c in sorted(dim_counts.items()):
        print(f"  {d}: {c}")
    print("\nBy difficulty:")
    for d, c in sorted(diff_counts.items()):
        print(f"  {d}: {c}")


if __name__ == "__main__":
    main()
