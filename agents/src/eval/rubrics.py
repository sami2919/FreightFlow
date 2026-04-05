from __future__ import annotations


def score_data_accuracy(
    extracted: dict,
    ground_truth: dict,
) -> float:
    """Score data accuracy by comparing extracted params to ground truth.
    Returns 0-100."""
    if not ground_truth:
        return 100.0
    if not extracted:
        return 0.0

    matches = 0
    total = len(ground_truth)

    for key, expected in ground_truth.items():
        actual = extracted.get(key)
        if actual is not None and str(actual).lower() == str(expected).lower():
            matches += 1

    return round((matches / total) * 100, 1)


def score_task_completion(
    agent_type: str,
    classification: str | None,
    verified: bool = False,
    load_matched: bool = False,
    appointment_booked: bool = False,
    status_updated: bool = False,
) -> float:
    """Score task completion based on agent type and outcomes.
    Returns 0-100."""
    if agent_type == "sales":
        score = 0.0
        if verified:
            score += 25.0
        if load_matched:
            score += 25.0
        if classification == "booked":
            score += 50.0
        elif classification in ("negotiation", "transferred", "failed_verification"):
            score += 25.0
        return score

    if agent_type == "scheduler":
        if appointment_booked:
            return 100.0
        return 25.0

    if agent_type == "check_call":
        if status_updated:
            return 100.0
        return 25.0

    return 50.0


def score_autonomy(
    transferred: bool,
    tool_calls: int,
    rounds: int,
) -> float:
    """Score autonomy — did the agent resolve without human help?
    Returns 0-100."""
    score = 100.0

    if transferred:
        score -= 50.0

    if tool_calls > 10:
        score -= min(20.0, (tool_calls - 10) * 2.0)

    return max(0.0, min(100.0, score))
