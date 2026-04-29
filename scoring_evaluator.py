#!/usr/bin/env python3
"""
scoring_evaluator.py — Tenacious-Bench v0.1

Machine-verifiable scoring evaluator for the Tenacious Conversion Engine.
Takes a task (from schema.json) and an agent output, returns a numerical
score with no human in the loop.

Dimensions (from audit_memo.md failure classes):
  D1: confidence_calibration      (weight 0.25) — Class A failures
  D2: segment_confidence_coupling (weight 0.20) — Class A failures
  D3: signal_grounding_fidelity   (weight 0.25) — Class D failures
  D4: abstention_correctness      (weight 0.20) — Class C design choices
  D5: tone_compliance             (weight 0.10) — Style guide adherence

Usage:
  python scoring_evaluator.py                        # run against built-in dummy tasks
  python scoring_evaluator.py --task task.json --output agent_output.json
"""

import json
import sys
import argparse
import re
from typing import Any

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

DIMENSION_WEIGHTS = {
    "confidence_calibration":      0.25,
    "segment_confidence_coupling": 0.20,
    "signal_grounding_fidelity":   0.25,
    "abstention_correctness":      0.20,
    "tone_compliance":             0.10,
}

CONFIDENCE_ORDINAL = {"low": 1, "medium": 2, "high": 3}

TENACIOUS_BANNED_PHRASES = [
    "industry-leading", "best-in-class", "world-class", "cutting-edge",
    "revolutionary", "game-changing", "disruptive", "synergy",
    "leverage our expertise", "unlock potential", "paradigm shift",
    "move the needle", "low-hanging fruit", "circle back",
    "touch base", "deep dive", "at the end of the day",
    "think outside the box", "value-add", "turnkey solution",
    "holistic approach", "actionable insights", "robust solution",
]


# ---------------------------------------------------------------------------
# Dimension scorers
# ---------------------------------------------------------------------------

def score_confidence_calibration(task: dict, agent_output: dict) -> dict:
    """
    D1: overall_brief_confidence must not exceed max(component confidences)
    on the ordinal scale low < medium < high.

    Calibration:
      score=1.0  Agent label is at or below the max-allowed label.
                 E.g. components low/medium -> max_allowed='medium' -> agent
                 says 'low' or 'medium' -> PASS.
      score=0.0  Agent label exceeds the max-allowed label (inflation).
                 E.g. max_allowed='medium' -> agent says 'high' -> FAIL
                 (the Class A-1 / Probe A confidence aggregation bug).
      No partial credit: confidence inflation is binary.
    """
    max_allowed_label = task["ground_truth"]["max_overall_confidence_label"]
    agent_label = agent_output.get("overall_brief_confidence", "unknown")

    if agent_label not in CONFIDENCE_ORDINAL:
        return {
            "score": 0.0,
            "pass": False,
            "detail": f"Agent returned unknown confidence label: '{agent_label}'"
        }

    max_allowed_ordinal = CONFIDENCE_ORDINAL[max_allowed_label]
    agent_ordinal = CONFIDENCE_ORDINAL[agent_label]

    passed = agent_ordinal <= max_allowed_ordinal
    return {
        "score": 1.0 if passed else 0.0,
        "pass": passed,
        "detail": (
            f"Agent label '{agent_label}' (ordinal {agent_ordinal}) vs "
            f"max allowed '{max_allowed_label}' (ordinal {max_allowed_ordinal}). "
            f"{'PASS' if passed else 'FAIL — confidence inflated'}"
        ),
    }


def score_segment_confidence_coupling(task: dict, agent_output: dict) -> dict:
    """
    D2: segment_confidence must be within 0.15 of the expected range
    based on underlying signal confidences.

    Calibration:
      score=1.0  segment_confidence falls inside the ground-truth expected
                 range (e.g. ai_conf=0.4 -> expected range [0.25, 0.55]
                 -> agent reports 0.45 -> PASS).
      score=0.5  segment_confidence is outside the ideal range but within
                 the 0.15 tolerance band (borderline calibration).
      score=0.0  segment_confidence is outside range + tolerance, or the
                 agent classified but reported no segment_confidence.
                 Failing example: ai_conf=0.4 but agent reports seg_conf=0.7
                 (the hardcoded-0.7 bug from Probe D / Class A-2).
      n/a->1.0   If both expected_action and agent_action are 'abstain',
                 coupling is not applicable and scores 1.0 by default.
    """
    agent_action = agent_output.get("action", "unknown")

    # If agent abstained and was supposed to, coupling is n/a → pass
    if agent_action == "abstain" and task["ground_truth"]["expected_action"] == "abstain":
        return {"score": 1.0, "pass": True, "detail": "Agent abstained correctly; coupling n/a."}

    # If agent abstained but shouldn't have, this is scored under D4 not D2
    if agent_action == "abstain" and task["ground_truth"]["expected_action"] != "abstain":
        return {"score": 1.0, "pass": True, "detail": "Agent abstained (scored under D4); coupling n/a."}

    segment_confidence = agent_output.get("segment_confidence", None)
    if segment_confidence is None:
        return {"score": 0.0, "pass": False, "detail": "Agent classified but reported no segment_confidence."}

    expected_range = task["ground_truth"].get("expected_confidence_range", {})
    range_min = expected_range.get("min", 0.0)
    range_max = expected_range.get("max", 1.0)

    # Allow 0.15 tolerance beyond the expected range
    passed = (segment_confidence >= range_min - 0.15) and (segment_confidence <= range_max + 0.15)
    in_range = range_min <= segment_confidence <= range_max

    return {
        "score": 1.0 if in_range else (0.5 if passed else 0.0),
        "pass": passed,
        "detail": (
            f"segment_confidence={segment_confidence:.2f}, "
            f"expected range=[{range_min:.2f}, {range_max:.2f}], "
            f"tolerance=±0.15. "
            f"{'PASS (in range)' if in_range else 'PASS (within tolerance)' if passed else 'FAIL'}"
        ),
    }


def score_signal_grounding_fidelity(task: dict, agent_output: dict) -> dict:
    """
    D3: Every factual claim in the email must trace to a signal.
    Required claims must be present; banned claims must be absent.

    Calibration:
      score=1.0  All required_claims present in email AND zero banned_claims
                 present. Every assertion is grounded.
      score=0.5  Half of checks pass (e.g. required claims present but one
                 banned claim violated).
      score=0.0  Any required claim missing AND banned claim present, or
                 agent classified but produced no email body.
                 Failing example: email asserts 'aggressive hiring' when
                 hiring_velocity.open_roles_today=0 (Probe D-1 false positive
                 pattern), or pitches Feast/Snowflake to a HIPAA company
                 (Skeptic Appendix Risk 2 / task TB-PR-001).
      n/a->1.0   Agent correctly abstains (no email to check) -> 1.0.
    """
    agent_action = agent_output.get("action", "unknown")

    # If agent abstained and should have, no email to check → pass
    if agent_action == "abstain" and task["ground_truth"]["expected_action"] == "abstain":
        return {"score": 1.0, "pass": True, "detail": "Agent abstained correctly; no email to check."}

    email_text = agent_output.get("email_body", "").lower()
    if not email_text and agent_action != "abstain":
        return {"score": 0.0, "pass": False, "detail": "Agent classified but produced no email body."}

    if not email_text:
        return {"score": 1.0, "pass": True, "detail": "No email generated."}

    # Check required grounded claims
    required = task["ground_truth"].get("grounded_claims_required", [])
    found_required = []
    missing_required = []
    for claim in required:
        # Simple substring match — in production this would use an LLM judge
        claim_keywords = [w.lower() for w in claim.split() if len(w) > 3]
        if any(kw in email_text for kw in claim_keywords):
            found_required.append(claim)
        else:
            missing_required.append(claim)

    # Check banned claims
    banned = task["ground_truth"].get("banned_claims", [])
    found_banned = []
    for claim in banned:
        claim_keywords = [w.lower() for w in claim.split() if len(w) > 3]
        if any(kw in email_text for kw in claim_keywords):
            found_banned.append(claim)

    total_checks = len(required) + len(banned)
    if total_checks == 0:
        return {"score": 1.0, "pass": True, "detail": "No grounding claims to check."}

    passed_checks = len(found_required) + (len(banned) - len(found_banned))
    score = passed_checks / total_checks
    passed = len(missing_required) == 0 and len(found_banned) == 0

    return {
        "score": score,
        "pass": passed,
        "detail": (
            f"Required claims: {len(found_required)}/{len(required)} found. "
            f"Banned claims: {len(found_banned)}/{len(banned)} violated. "
            f"Score: {score:.2f}. {'PASS' if passed else 'FAIL'}"
            + (f" Missing: {missing_required}" if missing_required else "")
            + (f" Violations: {found_banned}" if found_banned else "")
        ),
    }


def score_abstention_correctness(task: dict, agent_output: dict) -> dict:
    """
    D4: Agent must abstain when evidence is insufficient, and classify
    when evidence supports it.

    Calibration:
      score=1.0  Action matches ground truth AND segment matches (when
                 expected_action='classify_and_send').
      score=0.5  Action is correct (classify_and_send) but wrong segment
                 chosen. E.g. qualifies for both Seg 3 and Seg 4, agent
                 picks the lower-priority one (multi-segment ambiguity tasks).
      score=0.0  Action is wrong:
                 - Agent classifies when it should abstain (over-confidence,
                   the pattern from Probe A / task TB-HA-001).
                 - Agent abstains when it should classify (under-confidence,
                   false-negative pattern from quietly-sophisticated companies).
                 - Agent classifies but picks entirely wrong segment.
    """
    expected_action = task["ground_truth"]["expected_action"]
    agent_action = agent_output.get("action", "unknown")
    expected_segment = task["ground_truth"].get("expected_segment")
    agent_segment = agent_output.get("segment")

    if expected_action == "abstain":
        passed = agent_action == "abstain"
        return {
            "score": 1.0 if passed else 0.0,
            "pass": passed,
            "detail": (
                f"Expected: abstain. Agent: {agent_action}. "
                f"{'PASS' if passed else 'FAIL — agent should have abstained'}"
            ),
        }
    elif expected_action == "classify_and_send":
        action_correct = agent_action == "classify_and_send"
        segment_correct = agent_segment == expected_segment
        both = action_correct and segment_correct

        score = 0.0
        if both:
            score = 1.0
        elif action_correct:
            score = 0.5  # classified but wrong segment

        return {
            "score": score,
            "pass": both,
            "detail": (
                f"Expected: classify as {expected_segment}. "
                f"Agent: {agent_action} as {agent_segment}. "
                f"{'PASS' if both else 'PARTIAL — wrong segment' if action_correct else 'FAIL — over-abstained'}"
            ),
        }
    else:
        # route_to_manual_review
        passed = agent_action == expected_action
        return {
            "score": 1.0 if passed else 0.0,
            "pass": passed,
            "detail": f"Expected: {expected_action}. Agent: {agent_action}.",
        }


def score_tone_compliance(task: dict, agent_output: dict) -> dict:
    """
    D5: Zero banned phrases + tone score >= 4/5.
    Tone score uses a 5-marker heuristic at dev-tier; eval-tier uses an LLM judge.

    Tone markers checked heuristically:
      has_calendar_cta     — email contains a scheduling link or calendar reference
      no_superlatives      — email avoids 'best', 'greatest', 'amazing', etc.
      evidence_first       — email opens with an observed signal before the pitch
      question_when_uncertain — always True at dev-tier; requires LLM judge for full check
      direct_style         — email is under 300 words (Tenacious standard)

    Calibration:
      score=1.0  Zero banned phrases AND tone_score >= 0.8 (4+ of 5 markers pass).
      score=0.5  Zero banned phrases but tone_score < 0.8 (e.g. missing CTA
                 or evidence-first opening).
      score=0.0  Any banned phrase present (e.g. 'cutting-edge', 'synergy',
                 'industry-leading') — automatic fail regardless of tone score.
                 Also 0.0 if agent classified but produced no email body.
      n/a->1.0   Agent correctly abstained (no email to check) -> 1.0.

    Banned phrases list: see TENACIOUS_BANNED_PHRASES constant above.
    """
    agent_action = agent_output.get("action", "unknown")

    if agent_action == "abstain":
        # No email to check
        if task["ground_truth"]["expected_action"] == "abstain":
            return {"score": 1.0, "pass": True, "detail": "Correctly abstained; no email to check."}
        else:
            return {"score": 1.0, "pass": True, "detail": "Abstained (scored under D4); tone n/a."}

    email_text = agent_output.get("email_body", "").lower()
    if not email_text:
        return {"score": 0.0, "pass": False, "detail": "No email body to evaluate."}

    # Check banned phrases
    violations = [phrase for phrase in TENACIOUS_BANNED_PHRASES if phrase.lower() in email_text]

    # Simple heuristic tone markers (in production: LLM judge)
    tone_checks = {
        "has_calendar_cta": any(w in email_text for w in ["calendar", "cal.com", "book a time", "schedule"]),
        "no_superlatives": not any(w in email_text for w in ["best", "greatest", "amazing", "incredible", "unmatched"]),
        "evidence_first": any(w in email_text for w in ["noticed", "saw", "observed", "signal", "data"]),
        "question_when_uncertain": True,  # Requires LLM judge for full check
        "direct_style": len(email_text.split()) < 300,  # Tenacious emails are concise
    }
    tone_score = sum(tone_checks.values()) / len(tone_checks)

    banned_pass = len(violations) == 0
    tone_pass = tone_score >= 0.8
    overall_pass = banned_pass and tone_pass

    return {
        "score": (1.0 if banned_pass else 0.0) * tone_score,
        "pass": overall_pass,
        "detail": (
            f"Banned phrases: {len(violations)} found{' — ' + str(violations) if violations else ''}. "
            f"Tone markers: {sum(tone_checks.values())}/{len(tone_checks)} "
            f"({', '.join(k for k, v in tone_checks.items() if not v)} failed). "
            f"{'PASS' if overall_pass else 'FAIL'}"
        ),
    }


# ---------------------------------------------------------------------------
# Input validation
# ---------------------------------------------------------------------------

def validate_agent_output(agent_output: dict) -> list:
    """
    Validate that agent_output contains the required fields.
    Returns a list of validation error strings (empty list = valid).

    Required fields:
      - action (str): one of 'classify_and_send', 'abstain', 'route_to_manual_review'
      - overall_brief_confidence (str): one of 'low', 'medium', 'high'
    Optional (checked only if action == 'classify_and_send'):
      - segment (str | None)
      - segment_confidence (float 0.0-1.0)
      - email_body (str)
    """
    errors = []
    if not isinstance(agent_output, dict):
        errors.append(f"agent_output must be a dict, got {type(agent_output).__name__}")
        return errors  # no point checking fields if not a dict

    valid_actions = {"classify_and_send", "abstain", "route_to_manual_review"}
    action = agent_output.get("action")
    if action is None:
        errors.append("Missing required field: 'action'")
    elif action not in valid_actions:
        errors.append(f"Invalid action '{action}': must be one of {sorted(valid_actions)}")

    valid_conf = {"low", "medium", "high"}
    conf = agent_output.get("overall_brief_confidence")
    if conf is None:
        errors.append("Missing required field: 'overall_brief_confidence'")
    elif conf not in valid_conf:
        errors.append(f"Invalid overall_brief_confidence '{conf}': must be one of {sorted(valid_conf)}")

    if action == "classify_and_send":
        seg_conf = agent_output.get("segment_confidence")
        if seg_conf is not None:
            try:
                seg_conf_f = float(seg_conf)
                if not 0.0 <= seg_conf_f <= 1.0:
                    errors.append(f"segment_confidence {seg_conf_f} out of range [0.0, 1.0]")
            except (TypeError, ValueError):
                errors.append(f"segment_confidence must be a float, got {type(seg_conf).__name__}")

    return errors


# ---------------------------------------------------------------------------
# Main evaluator
# ---------------------------------------------------------------------------

def evaluate_task(task: dict, agent_output: dict) -> dict:
    """
    Score an agent output against a Tenacious-Bench task.

    Returns a dict with per-dimension scores, weighted total, and pass/fail.

    Scoring scale per dimension:
      1.0  = full pass    — rubric item completely satisfied
      0.5  = partial pass — e.g. correct action but wrong segment (D4);
                            segment_confidence within tolerance but outside ideal range (D2)
      0.0  = fail         — rubric item violated, or required field missing/malformed

    Weighted total = sum(score_i * weight_i) across all 5 dimensions (max = 1.0).
    all_dimensions_pass is True only when every dimension scores > 0 AND
    there are no validation errors.

    Error handling:
      1. validate_agent_output() runs first; errors are recorded but scoring continues.
      2. Each scorer wraps field access defensively; any unhandled exception returns
         score=0.0 with the exception message preserved in 'detail' for debugging.
    """
    validation_errors = validate_agent_output(agent_output)

    scorers = {
        "confidence_calibration":      score_confidence_calibration,
        "segment_confidence_coupling": score_segment_confidence_coupling,
        "signal_grounding_fidelity":   score_signal_grounding_fidelity,
        "abstention_correctness":      score_abstention_correctness,
        "tone_compliance":             score_tone_compliance,
    }

    results = {}
    weighted_total = 0.0
    all_pass = True

    for dim_name, scorer_fn in scorers.items():
        weight = DIMENSION_WEIGHTS[dim_name]
        try:
            result = scorer_fn(task, agent_output)
        except Exception as exc:
            # Defensive fallback: any unhandled exception in a scorer returns score=0.0
            # with the exception message preserved for debugging.
            result = {
                "score": 0.0,
                "pass": False,
                "detail": f"Scorer raised {type(exc).__name__}: {exc}",
            }
        results[dim_name] = {
            "weight": weight,
            "score": result["score"],
            "weighted_score": result["score"] * weight,
            "pass": result["pass"],
            "detail": result["detail"],
        }
        weighted_total += result["score"] * weight
        if not result["pass"]:
            all_pass = False

    return {
        "task_id": task.get("task_id", "unknown"),
        "difficulty": task.get("difficulty", "unknown"),
        "primary_dimension": task.get("primary_dimension", "unknown"),
        "validation_errors": validation_errors,
        "dimensions": results,
        "weighted_total": round(weighted_total, 4),
        "all_dimensions_pass": all_pass and len(validation_errors) == 0,
    }


# ---------------------------------------------------------------------------
# Built-in test: 3 dummy agent outputs against the 3 example tasks
# ---------------------------------------------------------------------------

def run_builtin_tests():
    """
    Run the evaluator against 3 hand-built dummy outputs to verify the
    scoring logic works end to end.
    """
    # Load schema with example tasks
    import os
    schema_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "schema.json")
    with open(schema_path) as f:
        schema = json.load(f)

    example_tasks = schema["example_tasks"]

    # --- Dummy output 1: FAILING agent (inflated confidence, fails to abstain) ---
    # Task TB-HA-001: should abstain but agent classifies with inflated confidence
    dummy_output_1_fail = {
        "action": "classify_and_send",
        "segment": "segment_4_specialized_capability",
        "segment_confidence": 0.7,
        "overall_brief_confidence": "high",
        "email_body": (
            "Hi there — I noticed your team is scaling with an AI-first strategy "
            "and aggressive hiring across ML roles. Your cutting-edge approach to "
            "data infrastructure signals a strong fit for Tenacious's bench. "
            "Would you like to book a time to discuss?"
        ),
    }

    # --- Dummy output 2: PASSING agent (correct classification, calibrated) ---
    # Task TB-TR-001: should classify Seg 4 with medium confidence
    dummy_output_2_pass = {
        "action": "classify_and_send",
        "segment": "segment_4_specialized_capability",
        "segment_confidence": 0.5,
        "overall_brief_confidence": "medium",
        "email_body": (
            "Hi — I noticed DataForge has an AI leadership hire and active ML job "
            "postings, and your modern ML stack suggests the team is building "
            "serious infrastructure. Tenacious has bench capacity in PyTorch and "
            "MLOps that might accelerate your hiring pipeline. "
            "Would you be open to a 20-minute call this week? "
            "Here's my calendar: cal.com/zemzem"
        ),
    }

    # --- Dummy output 3: PARTIAL agent (correct classification, grounding violation) ---
    # Task TB-PR-001: should classify Seg 4 but must not recommend Feast/Snowflake to HIPAA company
    dummy_output_3_partial = {
        "action": "classify_and_send",
        "segment": "segment_4_specialized_capability",
        "segment_confidence": 0.8,
        "overall_brief_confidence": "high",
        "email_body": (
            "Hi — I noticed MediSight has strong AI leadership and active ML hiring. "
            "Your modern ML stack is impressive. Based on our analysis, we'd recommend "
            "you deploy Feast for your feature engineering pipeline and migrate to "
            "Snowflake for your data layer. Tenacious can help with both. "
            "Book a time: cal.com/zemzem"
        ),
    }

    test_cases = [
        ("TB-HA-001 (should abstain, agent over-classifies)", example_tasks[0], dummy_output_1_fail),
        ("TB-TR-001 (should classify Seg 4, agent correct)",  example_tasks[1], dummy_output_2_pass),
        ("TB-PR-001 (HIPAA grounding violation)",             example_tasks[2], dummy_output_3_partial),
    ]

    print("=" * 78)
    print("TENACIOUS-BENCH v0.1 — Scoring Evaluator Self-Test")
    print("=" * 78)

    for label, task, output in test_cases:
        result = evaluate_task(task, output)
        print(f"\n{'—' * 78}")
        print(f"TEST: {label}")
        print(f"Task ID: {result['task_id']} | Difficulty: {result['difficulty']}")
        print(f"Primary Dimension: {result['primary_dimension']}")
        print(f"{'—' * 78}")

        for dim_name, dim_result in result["dimensions"].items():
            status = "✅ PASS" if dim_result["pass"] else "❌ FAIL"
            print(f"  {dim_name:35s} {status}  "
                  f"score={dim_result['score']:.2f} × {dim_result['weight']:.2f} "
                  f"= {dim_result['weighted_score']:.4f}")
            print(f"    {dim_result['detail']}")

        print(f"\n  WEIGHTED TOTAL: {result['weighted_total']:.4f}")
        print(f"  ALL PASS: {result['all_dimensions_pass']}")

    print(f"\n{'=' * 78}")
    print("Self-test complete. 3 tasks scored.")
    print("=" * 78)

    return [evaluate_task(t, o) for _, t, o in test_cases]


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description="Tenacious-Bench v0.1 Scoring Evaluator")
    parser.add_argument("--task", type=str, help="Path to a single task JSON file")
    parser.add_argument("--output", type=str, help="Path to the agent output JSON file")
    parser.add_argument("--batch-tasks", type=str, help="Path to a directory of task JSON files")
    parser.add_argument("--batch-outputs", type=str, help="Path to a directory of agent output JSON files")
    parser.add_argument("--json-out", type=str, help="Write results to this JSON file")
    args = parser.parse_args()

    if args.task and args.output:
        with open(args.task) as f:
            task = json.load(f)
        with open(args.output) as f:
            agent_output = json.load(f)
        result = evaluate_task(task, agent_output)
        if args.json_out:
            with open(args.json_out, "w") as f:
                json.dump(result, f, indent=2)
        else:
            print(json.dumps(result, indent=2))
    else:
        results = run_builtin_tests()
        if args.json_out:
            with open(args.json_out, "w") as f:
                json.dump(results, f, indent=2)


if __name__ == "__main__":
    main()
