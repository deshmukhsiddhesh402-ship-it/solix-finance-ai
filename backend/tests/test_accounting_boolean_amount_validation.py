import pytest

from app.services.accounting_engine import LedgerLine, build_trial_balance


def test_trial_balance_rejects_boolean_amounts():
    with pytest.raises(ValueError, match="not boolean"):
        build_trial_balance([
            LedgerLine("Cash", "asset", debit=True, credit=0.0),
            LedgerLine("Capital", "equity", debit=0.0, credit=1.0),
        ])
