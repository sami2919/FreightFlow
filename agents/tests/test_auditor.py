from __future__ import annotations

import pytest

from src.eval.rubrics import score_data_accuracy, score_task_completion, score_autonomy


def test_data_accuracy_perfect():
    extracted = {"mc_number": "123456", "carrier_name": "Test Carrier"}
    ground_truth = {"mc_number": "123456", "carrier_name": "Test Carrier"}
    score = score_data_accuracy(extracted, ground_truth)
    assert score == 100.0


def test_data_accuracy_partial():
    extracted = {"mc_number": "123456", "carrier_name": "Wrong Name"}
    ground_truth = {"mc_number": "123456", "carrier_name": "Test Carrier"}
    score = score_data_accuracy(extracted, ground_truth)
    assert 40 <= score <= 60


def test_data_accuracy_empty():
    score = score_data_accuracy({}, {"mc_number": "123456"})
    assert score == 0.0


def test_task_completion_sales_booked():
    score = score_task_completion(
        agent_type="sales",
        classification="booked",
        verified=True,
        load_matched=True,
    )
    assert score == 100.0


def test_task_completion_sales_declined():
    score = score_task_completion(
        agent_type="sales",
        classification="declined",
        verified=True,
        load_matched=True,
    )
    assert score == 50.0


def test_task_completion_sales_failed_verification():
    score = score_task_completion(
        agent_type="sales",
        classification="failed_verification",
        verified=False,
        load_matched=False,
    )
    assert score == 25.0


def test_autonomy_no_transfer():
    score = score_autonomy(transferred=False, tool_calls=5, rounds=2)
    assert score >= 80.0


def test_autonomy_with_transfer():
    score = score_autonomy(transferred=True, tool_calls=5, rounds=2)
    assert score <= 50.0
