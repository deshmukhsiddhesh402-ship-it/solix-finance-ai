import pytest
from datetime import date

from app.services.banking_engine import BankLine, BookLine, reconcile


def test_reconcile_rejects_negative_amounts():
    with pytest.raises(ValueError, match="cannot be negative"):
        reconcile(
            [BankLine("b1", date(2026, 1, 1), "bad", -1.0, "debit")],
            [],
        )


def test_reconcile_rejects_boolean_amounts():
    with pytest.raises(ValueError, match="must be numeric"):
        reconcile(
            [],
            [BookLine("k1", date(2026, 1, 1), "bad", True, "credit")],
        )
