from __future__ import annotations

import pytest

from src.tools.negotiate import evaluate_counteroffer, NegotiationResult


def test_accept_at_loadboard_rate():
    result = evaluate_counteroffer(
        loadboard_rate=2.50, counteroffer=2.50, round_num=1
    )
    assert result.action == "accept"
    assert result.rate == 2.50


def test_accept_below_loadboard_rate():
    result = evaluate_counteroffer(
        loadboard_rate=2.50, counteroffer=2.30, round_num=1
    )
    assert result.action == "accept"
    assert result.rate == 2.30


def test_counter_within_ceiling():
    result = evaluate_counteroffer(
        loadboard_rate=2.00, counteroffer=2.30, round_num=1
    )
    assert result.action == "counter"
    assert result.rate == pytest.approx(2.15, abs=0.01)


def test_accept_within_ceiling_final_round():
    result = evaluate_counteroffer(
        loadboard_rate=2.00, counteroffer=2.40, round_num=3, max_rounds=3
    )
    assert result.action == "accept"
    assert result.rate == 2.40


def test_decline_above_ceiling():
    result = evaluate_counteroffer(
        loadboard_rate=2.00, counteroffer=3.00, round_num=1
    )
    assert result.action == "best_and_final"
    assert result.rate == pytest.approx(2.50, abs=0.01)


def test_decline_after_best_and_final_rejected():
    result = evaluate_counteroffer(
        loadboard_rate=2.00, counteroffer=3.00, round_num=3, max_rounds=3,
        ceiling_multiplier=1.25,
    )
    assert result.action == "decline"


def test_custom_ceiling():
    result = evaluate_counteroffer(
        loadboard_rate=2.00, counteroffer=2.25, round_num=1,
        ceiling_multiplier=1.10,
    )
    assert result.action == "best_and_final"
    assert result.rate == pytest.approx(2.20, abs=0.01)


def test_counter_round_2():
    result = evaluate_counteroffer(
        loadboard_rate=2.00, counteroffer=2.30, round_num=2
    )
    assert result.action == "counter"
    assert result.rate == pytest.approx(2.15, abs=0.01)
