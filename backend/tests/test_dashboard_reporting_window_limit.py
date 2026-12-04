from datetime import date
import pytest
from fastapi import HTTPException
from app.routers.dashboard import _date_range

def test_dashboard_rejects_reporting_window_over_one_year():
    with pytest.raises(HTTPException) as exc:
        _date_range(date(2024,1,1), date(2025,1,2))
    assert exc.value.status_code == 422

def test_dashboard_accepts_one_year_window():
    assert _date_range(date(2024,1,1), date(2024,12,31)) == (date(2024,1,1), date(2024,12,31))
