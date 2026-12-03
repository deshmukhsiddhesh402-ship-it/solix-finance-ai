import pytest
from fastapi import HTTPException

from app.routers.tax import (
    GstRequest, Gstr3bRequest, IncomeTaxRequest,
    gst_calculate, gst_gstr3b, income_tax_new_regime,
)


def test_gst_endpoint_returns_422_for_invalid_calculator_input():
    with pytest.raises(HTTPException) as error:
        gst_calculate(GstRequest(taxable_value=-1, gst_rate_pct=18, is_interstate=True))
    assert error.value.status_code == 422


def test_gstr3b_endpoint_returns_422_for_invalid_line_input():
    req = Gstr3bRequest(lines=[{"taxable_value": -10, "gst_rate_pct": 18, "is_interstate": True}])
    with pytest.raises(HTTPException) as error:
        gst_gstr3b(req)
    assert error.value.status_code == 422


def test_income_tax_endpoint_returns_422_for_negative_income():
    with pytest.raises(HTTPException) as error:
        income_tax_new_regime(IncomeTaxRequest(gross_salary=-1))
    assert error.value.status_code == 422
