from datetime import date

import pytest

from app.services.banking_engine import BankLine, BookLine


@pytest.mark.parametrize("line_cls", [BankLine, BookLine])
def test_transaction_id_must_be_non_empty(line_cls):
    with pytest.raises(ValueError, match="transaction id"):
        line_cls("", date(2026, 1, 1), "cash", 100.0, "credit")


@pytest.mark.parametrize("line_cls", [BankLine, BookLine])
def test_transaction_date_must_be_a_date(line_cls):
    with pytest.raises(ValueError, match="transaction date"):
        line_cls("txn-1", "2026-01-01", "cash", 100.0, "credit")


@pytest.mark.parametrize("line_cls", [BankLine, BookLine])
def test_transaction_type_must_be_credit_or_debit(line_cls):
    with pytest.raises(ValueError, match="transaction type"):
        line_cls("txn-1", date(2026, 1, 1), "cash", 100.0, "transfer")


def test_valid_bank_and_book_lines_preserve_input():
    bank = BankLine("bank-1", date(2026, 1, 1), "cash receipt", 100.0, "credit", "UPI")
    book = BookLine("book-1", date(2026, 1, 1), "cash receipt", 100.0, "credit")
    assert bank.id == "bank-1"
    assert book.txn_type == "credit"
