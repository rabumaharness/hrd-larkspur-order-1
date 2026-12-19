import pytest
from datetime import datetime, timezone, timedelta
from decimal import Decimal
from pack.src.calc_calculate_credit import calculate_credit
from harness.kernel.testing import calc_view

def test_full_complaint_missing_within_window():
    v = calc_view(
        snapshot={},
        facts={'intent': 'complaint_missing', 'within_change_window': False, 'within_complaint_window': True},
        params={'change_window_hours': 48, 'complaint_window_days': 7, 'amount': 5000},
        vars={},
        now='2026-01-02T10:00:00+00:00'
    )
    assert calculate_credit(v) == 5000

def test_complaint_spoiled_within_window():
    v = calc_view(
        snapshot={},
        facts={'intent': 'complaint_spoiled', 'within_change_window': True, 'within_complaint_window': True},
        params={'change_window_hours': 48, 'complaint_window_days': 7, 'amount': 1500},
        vars={},
        now='2026-01-02T10:00:00+00:00'
    )
    assert calculate_credit(v) == 1500

def test_complaint_outside_window():
    v = calc_view(
        snapshot={},
        facts={'intent': 'complaint_missing', 'within_change_window': False, 'within_complaint_window': False},
        params={'change_window_hours': 48, 'complaint_window_days': 7, 'amount': 2000},
        vars={},
        now='2026-01-02T10:00:00+00:00'
    )
    assert calculate_credit(v) == 0

def test_cancel_within_change_window():
    v = calc_view(
        snapshot={},
        facts={'intent': 'cancel', 'within_change_window': True, 'within_complaint_window': False},
        params={'change_window_hours': 48, 'complaint_window_days': 7, 'amount': 1000},
        vars={},
        now='2026-01-02T10:00:00+00:00'
    )
    assert calculate_credit(v) == 1000

def test_cancel_outside_change_window():
    v = calc_view(
        snapshot={},
        facts={'intent': 'cancel', 'within_change_window': False, 'within_complaint_window': False},
        params={'change_window_hours': 48, 'complaint_window_days': 7, 'amount': 1000},
        vars={},
        now='2026-01-02T10:00:00+00:00'
    )
    assert calculate_credit(v) == 0

def test_other_intent():
    v = calc_view(
        snapshot={},
        facts={'intent': 'other', 'within_change_window': True, 'within_complaint_window': False},
        params={'change_window_hours': 48, 'complaint_window_days': 7, 'amount': 750},
        vars={},
        now='2026-01-02T10:00:00+00:00'
    )
    assert calculate_credit(v) == 0

def test_missing_fact_raises():
    with pytest.raises(ValueError):
        v = calc_view(
            snapshot={},
            facts={'intent': 'complaint_missing'},  # missing within_complaint_window
            params={'change_window_hours': 48, 'complaint_window_days': 7, 'amount': 500},
            vars={},
            now='2026-01-02T10:00:00+00:00'
        )
        calculate_credit(v)

def test_boundary_negative_amount():
    v = calc_view(
        snapshot={},
        facts={'intent': 'complaint_missing', 'within_change_window': True, 'within_complaint_window': True},
        params={'change_window_hours': 48, 'complaint_window_days': 7, 'amount': -100},
        vars={},
        now='2026-01-02T10:00:00+00:00'
    )
    # Negative amount should be capped to 0
    assert calculate_credit(v) == 0
