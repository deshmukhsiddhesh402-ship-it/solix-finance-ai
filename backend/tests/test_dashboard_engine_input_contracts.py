from datetime import date

from app.services.dashboard_engine import compute_dashboard_kpis, monthly_trend


def test_dashboard_kpis_tolerate_missing_account_name_for_keyword_buckets():
    result = compute_dashboard_kpis([
        {"date": date(2026, 1, 1), "account_name": None, "account_type": "liability", "debit": 0.0, "credit": 10.0},
        {"date": date(2026, 1, 1), "account_name": "Sales", "account_type": "income", "debit": 0.0, "credit": 100.0},
    ])
    assert result["payables"] == 0.0
    assert result["gst_liability"] == 0.0
    assert result["tds_payable"] == 0.0


def test_monthly_trend_accepts_iso_date_strings():
    result = monthly_trend([
        {"date": "2026-02-15", "account_name": "Sales", "account_type": "income", "debit": 0.0, "credit": 25.0},
    ])
    assert result == [{"month": "2026-02", "revenue": 25.0, "expenses": 0.0}]
