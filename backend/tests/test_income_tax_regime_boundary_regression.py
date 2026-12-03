import pytest

from app.services.tax_engine import calculate_income_tax_new_regime


@pytest.mark.parametrize("gross_salary,expected_taxable,rebate", [
    (75_000, 0, True),
    (475_000, 400_000, True),
    (1_275_000, 1_200_000, True),
    (1_275_001, 1_200_001, False),
])
def test_new_regime_taxable_income_and_rebate_boundary(gross_salary, expected_taxable, rebate):
    result = calculate_income_tax_new_regime(gross_salary)

    assert result["taxable_income"] == expected_taxable
    assert result["rebate_87a_applied"] is rebate
    if rebate:
        assert result["total_tax_payable"] == 0.0
    else:
        assert result["total_tax_payable"] > 0.0


def test_new_regime_tax_rejects_negative_or_nonfinite_income():
    with pytest.raises(ValueError, match="finite"):
        calculate_income_tax_new_regime(float("inf"))
    with pytest.raises(ValueError, match="non-negative"):
        calculate_income_tax_new_regime(-1)
