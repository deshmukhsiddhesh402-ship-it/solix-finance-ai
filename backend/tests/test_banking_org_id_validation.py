import pytest
from fastapi import HTTPException

from app.routers.banking import reconcile_endpoint, ReconcileRequest


def test_reconcile_endpoint_rejects_invalid_org_id(monkeypatch):
    monkeypatch.setattr("app.routers.banking.require_permission", lambda *_: None)
    req = ReconcileRequest(bank_lines=[], book_lines=[])
    with pytest.raises(HTTPException) as exc:
        reconcile_endpoint(req=req, org_id="not-a-uuid", _user="ignored")
    assert exc.value.status_code == 422
    assert exc.value.detail == "Invalid organization identifier."


def test_reconcile_endpoint_accepts_uuid_org_id(monkeypatch):
    monkeypatch.setattr("app.routers.banking.reconcile", lambda *args: {
        "matches": [], "ambiguous_matches": [],
        "unmatched_bank": [], "unmatched_book": [],
        "totals": {"deposits_not_credited": 0.0, "outstanding_cheques": 0.0},
    })
    req = ReconcileRequest(bank_lines=[], book_lines=[])
    result = reconcile_endpoint(req=req, org_id="00000000-0000-0000-0000-000000000001", _user="ignored")
    assert result["reconciliation_statement"]["balance_as_per_books"] == 0.0
