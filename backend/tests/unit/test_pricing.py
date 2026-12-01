import pytest
from decimal import Decimal

from app.utils.helpers import money, price_for_weight, sha256


def test_price_formula():
    total = price_for_weight(Decimal("1800000"), 500, 2, Decimal("120000"))
    assert total == Decimal("2040000.00")

    assert price_for_weight(Decimal("1800000"), 270, 1, Decimal("0")) == Decimal("486000.00")
    assert price_for_weight(Decimal("1800000"), 1999, 1, Decimal("0")) == Decimal("3598200.00")


def test_rejects_invalid_weight():
    with pytest.raises(ValueError):
        price_for_weight(Decimal("1000"), 0, 1)


def test_hash_stable():
    assert sha256("abc") == sha256("abc")
    assert sha256("abc") != sha256("abd")


def test_money_rounding():
    assert money("1.235") == Decimal("1.24")
