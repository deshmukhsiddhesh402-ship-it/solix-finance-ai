import pytest

from app.services.tax_engine import calculate_gst, calculate_tds, gstr3b_summary


def test_gst_interstate_and_intrastate_outputs_are_distinct_and_total_consistent():
    interstate = calculate_gst(10_000.0, 18.0, True)
    intrastate = calculate_gst(10_000.0, 18.0, False)

    assert interstate == {
        "taxable_value": 10_000.0, "igst": 1_800.0, "cgst": 0.0,
        "sgst": 0.0, "total_tax": 1_800.0, "invoice_total": 11_800.0,
    }
    assert intrastate["igst"] == 0.0
    assert intrastate["cgst"] == intrastate["sgst"] == 900.0
    assert intrastate["total_tax"] == 1_800.0
    assert intrastate["invoice_total"] == 11_800.0


def test_gstr3b_summary_floors_net_payable_at_zero_when_itc_exceeds_output_tax():
    result = gstr3b_summary([], input_tax_credit=500.0)

    assert result["total_taxable_value"] == 0.0
    assert result["total_output_tax"] == 0.0
    assert result["input_tax_credit_claimed"] == 500.0
    assert result["net_gst_payable"] == 0.0


def test_tds_no_pan_rate_and_net_payment_follow_engine_contract():
    result = calculate_tds(10_000.0, "194A", has_pan=False)

    assert result["rate_applied_pct"] == 20.0
    assert result["tds_amount"] == 2_000.0
    assert result["net_payment"] == 8_000.0


@pytest.mark.parametrize("value,rate", [(-1.0, 18.0), (100.0, -0.1), (100.0, 100.1), (float("inf"), 18.0)])
def test_gst_rejects_negative_nonfinite_and_out_of_range_inputs(value, rate):
    with pytest.raises(ValueError):
        calculate_gst(value, rate, True)
