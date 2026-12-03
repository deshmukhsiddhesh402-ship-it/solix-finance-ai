from datetime import date

from app.services.banking_engine import BankLine, BookLine, reconcile, reconciled_balance


def test_reconcile_matches_same_amount_type_within_date_window():
    bank = [BankLine("bank-1", date(2026, 4, 5), "NEFT credit", 1250.0, "credit")]
    books = [BookLine("book-1", date(2026, 4, 7), "Customer receipt", 1250.0, "credit")]

    result = reconcile(bank, books)

    assert result["matched_count"] == 1
    assert result["matched"][0]["bank_id"] == "bank-1"
    assert result["matched"][0]["book_id"] == "book-1"
    assert result["ambiguous_matches"] == []
    assert result["totals"] == {
        "outstanding_cheques": 0,
        "deposits_not_credited": 0,
        "bank_only_credits": 0,
        "bank_only_debits": 0,
    }


def test_reconcile_keeps_equal_date_candidates_ambiguous_for_review():
    bank = [BankLine("bank-1", date(2026, 4, 5), "Transfer", 500.0, "debit")]
    books = [
        BookLine("book-1", date(2026, 4, 5), "Payment A", 500.0, "debit"),
        BookLine("book-2", date(2026, 4, 5), "Payment B", 500.0, "debit"),
    ]

    result = reconcile(bank, books)

    assert result["matched_count"] == 0
    assert result["ambiguous_matches"][0]["book_candidate_ids"] == ["book-1", "book-2"]
    assert result["outstanding_cheques"] == []
    assert result["totals"]["outstanding_cheques"] == 0


def test_reconciled_balance_uses_bank_plus_uncredited_deposits_less_cheques():
    assert reconciled_balance(10_000.0, 1_250.0, 800.0) == 9_550.0
