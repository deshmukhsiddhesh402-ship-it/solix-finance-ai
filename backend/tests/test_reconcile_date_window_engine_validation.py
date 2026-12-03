from datetime import date

import pytest

from app.services.banking_engine import BankLine, BookLine, reconcile


@pytest.mark.parametrize("window", [-1, 1.5, True, "5"])
def test_reconcile_rejects_invalid_date_window_values(window):
    with pytest.raises(ValueError, match="non-negative integer"):
        reconcile([], [], date_window_days=window)


def test_reconcile_accepts_zero_day_window_for_same_date_transactions():
    bank = [BankLine("b1", date(2026, 1, 1), "payment", 50, "debit")]
    books = [BookLine("l1", date(2026, 1, 1), "payment", 50, "debit")]

    assert reconcile(bank, books, date_window_days=0)["matched_count"] == 1
