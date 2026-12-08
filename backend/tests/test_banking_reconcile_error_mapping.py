import pytest
from fastapi import HTTPException

from app.routers import banking


def test_reconcile_endpoint_maps_engine_value_error_to_422(monkeypatch):
    request = banking.ReconcileRequest(bank_lines=[], book_lines=[])

    def raise_validation_error(*_args, **_kwargs):
        raise ValueError("invalid reconciliation input")

    monkeypatch.setattr(banking, "reconcile", raise_validation_error)

    with pytest.raises(HTTPException) as exc_info:
        banking.reconcile_endpoint(request, org_id="org-1", _user="user-1")

    assert exc_info.value.status_code == 422
    assert exc_info.value.detail == "invalid reconciliation input"


def test_reconcile_endpoint_does_not_swallow_unexpected_errors(monkeypatch):
    request = banking.ReconcileRequest(bank_lines=[], book_lines=[])

    def raise_unexpected_error(*_args, **_kwargs):
        raise RuntimeError("database unavailable")

    monkeypatch.setattr(banking, "reconcile", raise_unexpected_error)

    with pytest.raises(RuntimeError, match="database unavailable"):
        banking.reconcile_endpoint(request, org_id="org-1", _user="user-1")
