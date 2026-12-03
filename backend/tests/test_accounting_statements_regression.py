import pytest

from app.services.accounting_engine import build_balance_sheet, build_profit_and_loss, financial_ratios


def test_profit_and_loss_and_balance_sheet_roll_profit_into_equity():
    rows = [
        {"account": "Cash", "type": "asset", "debit": 1500, "credit": 0},
        {"account": "Loan", "type": "liability", "debit": 0, "credit": 500},
        {"account": "Capital", "type": "equity", "debit": 0, "credit": 700},
        {"account": "Sales", "type": "income", "debit": 0, "credit": 600},
        {"account": "Rent", "type": "expense", "debit": 300, "credit": 0},
    ]

    pnl = build_profit_and_loss(rows)
    balance_sheet = build_balance_sheet(rows, pnl["net_profit"])

    assert pnl == {"total_income": 600, "total_expense": 300, "net_profit": 300}
    assert balance_sheet == {
        "total_assets": 1500, "total_liabilities": 500,
        "total_equity": 1000, "balances": True,
    }


def test_financial_ratios_return_none_when_denominator_is_zero():
    result = financial_ratios(100, 0, 20, 10, 0, 5, 0, 100)

    assert result["current_ratio"] is None
    assert result["quick_ratio"] is None
    assert result["debt_to_equity"] is None
    assert result["net_profit_margin_pct"] is None
    assert result["return_on_assets_pct"] == 5.0
    assert result["return_on_equity_pct"] is None


def test_balance_sheet_rejects_boolean_net_profit():
    with pytest.raises(ValueError, match="finite number"):
        build_balance_sheet([], True)
