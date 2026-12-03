import pytest

from app.services.accounting_engine import LedgerLine, build_trial_balance, wdv_depreciation_schedule


def test_trial_balance_aggregates_account_lines_and_balances():
    result = build_trial_balance([
        LedgerLine("Cash", "asset", debit=1_000, credit=0),
        LedgerLine("Revenue", "income", debit=0, credit=700),
        LedgerLine("Expense", "expense", debit=300, credit=0),
    ])

    assert result["is_balanced"] is True
    assert result["total_debit"] == 1_000
    assert result["total_credit"] == 1_000
    assert {row["account"]: row for row in result["rows"]}["Cash"]["debit"] == 1_000


def test_trial_balance_rejects_account_type_drift_and_nonfinite_amounts():
    with pytest.raises(ValueError, match="multiple account types"):
        build_trial_balance([
            LedgerLine("Cash", "asset", debit=100),
            LedgerLine("Cash", "expense", debit=20),
        ])

    with pytest.raises(ValueError, match="finite"):
        build_trial_balance([LedgerLine("Cash", "asset", debit=float("inf"))])


def test_wdv_schedule_rolls_forward_closing_value_each_period():
    schedule = wdv_depreciation_schedule(1_000.0, 20.0, 3)

    assert schedule == [
        {"year": 1, "depreciation": 200.0, "closing_wdv": 800.0},
        {"year": 2, "depreciation": 160.0, "closing_wdv": 640.0},
        {"year": 3, "depreciation": 128.0, "closing_wdv": 512.0},
    ]
