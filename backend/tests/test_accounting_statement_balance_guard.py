from fastapi import HTTPException
from app.routers.accounting import profit_and_loss, TrialBalanceRequest, LedgerLineIn

def test_profit_and_loss_rejects_unbalanced_books():
    req=TrialBalanceRequest(lines=[LedgerLineIn(account_name="Cash",account_type="asset",debit=100),LedgerLineIn(account_name="Sales",account_type="income",credit=90)])
    try: profit_and_loss(req)
    except HTTPException as exc: assert exc.status_code==422
    else: raise AssertionError("unbalanced statement input must be rejected")
