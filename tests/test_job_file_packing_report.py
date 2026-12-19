import pytest
from harness.kernel.testing import job_view
from pack.src.job_file_packing_report import file_packing_report

@pytest.mark.parametrize('history,expected_a,expected_b', [
    ([{'entity': 'A', 'kind': 'pack', 'state': 'done', 'status': 'ok', 'rule_id': '1', 'policy_version': '1', 'at': '2026-01-01 10:00', 'money': {'move': 100}}, {'entity': 'B', 'kind': 'pack', 'state': 'done', 'status': 'ok', 'rule_id': '2', 'policy_version': '1', 'at': '2026-01-02 12:00', 'money': {'move': 200}}], 100, 200),
    ([{'entity': 'A', 'kind': 'pack', 'state': 'done', 'status': 'ok', 'rule_id': '1', 'policy_version': '1', 'at': '2026-01-01 10:00', 'money': {'move': 150}}, {'entity': 'A', 'kind': 'pack', 'state': 'done', 'status': 'ok', 'rule_id': '2', 'policy_version': '1', 'at': '2026-01-02 12:00', 'money': {'move': 250}}], 400, 0),
])
def test_basic_packing_report(history, expected_a, expected_b):
    v = job_view(
        history=history,
        params={'change_window_hours': 48, 'complaint_window_days': 7, 'amount': 0},
        templates={'packing_report_summary': 'Entity A: {entity_A}, Entity B: {entity_B}'},
        period='2026-01-02'
    )
    result = file_packing_report(v)
    assert result['effects'][0]['effect'] == 'file_report'
    body = result['effects'][0]['args']['body']
    expected_a_str = f"${expected_a // 100}.{expected_a % 100:02d}" if expected_a >= 100 else f"$0.0{expected_a % 100}" if expected_a < 10 else f"$0.{expected_a % 100:02d}"
    expected_b_str = f"${expected_b // 100}.{expected_b % 100:02d}" if expected_b >= 100 else f"$0.0{expected_b % 100}" if expected_b < 10 else f"$0.{expected_b % 100:02d}"
    assert body == f'Entity A: {expected_a_str}, Entity B: {expected_b_str}'

def test_summary_text():
    v = job_view(
        history=[],
        params={'change_window_hours': 48, 'complaint_window_days': 7, 'amount': 0},
        templates={'packing_report_summary': 'No data'},
        period='2026-01-02'
    )
    result = file_packing_report(v)
    assert result['summary'] == 'Weekly packing report for 2026-01-02'

def test_empty_history():
    v = job_view(
        history=[],
        params={},
        templates={'packing_report_summary': 'A: {entity_A}, B: {entity_B}'},
        period='2026-01-02'
    )
    result = file_packing_report(v)
    assert result['effects'][0]['args']['body'] == 'A: $0.00, B: $0.00'

def test_mixed_entities():
    v = job_view(
        history=[
            {'entity': 'A', 'money': {'move': 50}},
            {'entity': 'B', 'money': {'move': 75}},
            {'entity': 'A', 'money': {'move': 25}},
        ],
        params={},
        templates={'packing_report_summary': 'A: {entity_A} B: {entity_B}'},
        period='2026-01-02'
    )
    result = file_packing_report(v)
    assert result['effects'][0]['args']['body'] == 'A: $0.75 B: $0.75'

def test_no_money_field():
    v = job_view(
        history=[{'entity': 'A', 'kind': 'pack'}],
        params={},
        templates={'packing_report_summary': 'A: {entity_A}, B: {entity_B}'},
        period='2026-01-02'
    )
    result = file_packing_report(v)
    assert result['effects'][0]['args']['body'] == 'A: $0.00, B: $0.00'
