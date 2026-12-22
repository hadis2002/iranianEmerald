import pytest

from app.api.v1.reports import cell


@pytest.mark.parametrize(
    "value", ["=SUM(A1:A3)", " +1+2", "@SUM(A1:A3)", "-1+2", "\t=1", "\r=2"]
)
def test_csv_neutralizes_spreadsheet_formulas(value):
    assert cell(value).startswith("'")


def test_csv_preserves_normal_financial_values():
    assert cell("127.50") == "127.50"
    assert cell("DMG-123") == "DMG-123"
