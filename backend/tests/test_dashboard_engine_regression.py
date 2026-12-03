from datetime import date

from app.services.dashboard_engine import (
    compute_dashboard_kpis,
    expense_breakdown,
    monthly_trend,
)


def test_dashboard_kpis_keep_revenue_expenses_and_profit_signs_consistent():
    entries = [
        {"date": date(2026, 1, 5), "account_name": "Sales", "account_type": "income", "debit": 0, "credit": 1200},
        {"date": date(2026, 1, 5), "account_name": "Office Expense", "account_type": "expense", "debit": 250, "credit": 0},
        {"date": date(2026, 1, 5), "account_name": "Sales Return", "account_type": "income", "debit": 100, "credit": 0},
    ]

    result = compute_dashboard_kpis(entries)

    assert result["revenue"] == 1100
    assert result["expenses"] == 250
    assert result["net_profit"] == 850
    assert result["profit_margin_pct"] == 77.27


def test_dashboard_liability_buckets_are_mutually_exclusive_by_keyword_priority():
    entries = [
        {"date": date(2026, 1, 1), "account_name": "GST Output Payable", "account_type": "liability", "debit": 0, "credit": 500},
        {"date": date(2026, 1, 1), "account_name": "TDS Payable", "account_type": "liability", "debit": 0, "credit": 200},
        {"date": date(2026, 1, 1), "account_name": "Trade Payable", "account_type": "liability", "debit": 0, "credit": 300},
    ]

    result = compute_dashboard_kpis(entries)

    assert result["gst_liability"] == 500
    assert result["tds_payable"] == 200
    assert result["payables"] == 300


def test_monthly_trend_is_chronological_and_groups_revenue_and_expenses():
    entries = [
        {"date": date(2026, 2, 2), "account_name": "Sales", "account_type": "income", "debit": 0, "credit": 900},
        {"date": date(2026, 1, 2), "account_name": "Sales", "account_type": "income", "debit": 0, "credit": 700},
        {"date": date(2026, 2, 3), "account_name": "Rent", "account_type": "expense", "debit": 200, "credit": 0},
    ]

    result = monthly_trend(entries)

    assert result == [
        {"month": "2026-01", "revenue": 700, "expenses": 0.0},
        {"month": "2026-02", "revenue": 900, "expenses": 200},
    ]


def test_expense_breakdown_sorts_largest_first_and_omits_nonpositive_totals():
    entries = [
        {"date": date(2026, 1, 1), "account_name": "Rent", "account_type": "expense", "debit": 400, "credit": 0},
        {"date": date(2026, 1, 1), "account_name": "Travel", "account_type": "expense", "debit": 150, "credit": 0},
        {"date": date(2026, 1, 1), "account_name": "Reversal", "account_type": "expense", "debit": 0, "credit": 500},
    ]

    result = expense_breakdown(entries)

    assert result == [
        {"name": "Rent", "value": 400},
        {"name": "Travel", "value": 150},
    ]
