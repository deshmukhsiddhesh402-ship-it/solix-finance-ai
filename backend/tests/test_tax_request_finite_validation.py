import math
import pytest
from pydantic import ValidationError
from app.routers.tax import GstRequest

def test_gst_rejects_non_finite_values():
    with pytest.raises(ValidationError): GstRequest(taxable_value=math.inf,gst_rate_pct=18,is_interstate=True)
