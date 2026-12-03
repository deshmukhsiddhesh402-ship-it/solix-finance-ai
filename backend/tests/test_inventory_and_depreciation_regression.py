import pytest

from app.services.accounting_engine import InventoryTxn, inventory_valuation, straight_line_depreciation


def test_fifo_and_lifo_produce_distinct_expected_cogs_and_closing_values():
    transactions = [
        InventoryTxn("purchase", 10, 10),
        InventoryTxn("purchase", 10, 20),
        InventoryTxn("sale", 12, 0),
    ]

    fifo = inventory_valuation(transactions, "FIFO")
    lifo = inventory_valuation(transactions, "LIFO")

    assert fifo == {
        "method": "FIFO", "closing_quantity": 8.0,
        "closing_inventory_value": 160.0, "cogs": 140.0,
    }
    assert lifo == {
        "method": "LIFO", "closing_quantity": 8.0,
        "closing_inventory_value": 80.0, "cogs": 220.0,
    }


def test_weighted_average_cost_reduces_remaining_inventory_proportionally():
    result = inventory_valuation([
        InventoryTxn("purchase", 10, 10),
        InventoryTxn("purchase", 10, 20),
        InventoryTxn("sale", 5, 0),
    ], "WAVG")

    assert result == {
        "method": "WAVG", "closing_quantity": 15.0,
        "closing_inventory_value": 225.0, "cogs": 75.0,
    }


def test_inventory_valuation_rejects_sale_beyond_available_quantity():
    with pytest.raises(ValueError, match="exceeds available"):
        inventory_valuation([
            InventoryTxn("purchase", 2, 100),
            InventoryTxn("sale", 3, 0),
        ], "FIFO")


def test_straight_line_depreciation_uses_cost_less_salvage_over_life():
    assert straight_line_depreciation(12_000, 2_000, 5) == 2_000.0


def test_straight_line_depreciation_rejects_salvage_above_cost():
    with pytest.raises(ValueError, match="salvage cannot exceed"):
        straight_line_depreciation(1_000, 1_001, 5)
