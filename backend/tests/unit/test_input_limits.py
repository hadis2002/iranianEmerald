import pytest
from pydantic import ValidationError

from app.schemas.common import (
    AddressIn,
    ExportRequestIn,
    ProfileUpdateIn,
    WholesaleRequestIn,
)


@pytest.mark.parametrize(
    "model,valid,field,size",
    [
        (
            AddressIn,
            {"full_name": "QA", "phone": "1", "city": "QA", "line1": "QA"},
            "line1",
            255,
        ),
        (ProfileUpdateIn, {}, "first_name", 120),
        (
            WholesaleRequestIn,
            {
                "name": "QA",
                "email": "qa@example.com",
                "phone": "1",
                "country": "IR",
                "city": "QA",
                "packaging_code": "bulk",
                "weight_g": 5000,
            },
            "phone",
            32,
        ),
        (
            ExportRequestIn,
            {
                "contact_name": "QA",
                "company": "QA",
                "email": "qa@example.com",
                "phone": "1",
                "country": "TR",
                "city": "QA",
                "packaging_code": "export",
                "weight_g": 5000,
            },
            "city",
            120,
        ),
    ],
)
def test_oversized_database_fields_are_rejected_before_persistence(
    model, valid, field, size
):
    model(**{**valid, field: "a" * size})
    with pytest.raises(ValidationError):
        model(**{**valid, field: "a" * (size + 1)})
