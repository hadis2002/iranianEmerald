import pytest

from app.services.locations import COUNTRIES, is_valid_location, list_countries
from app.services.sales import Sale


def test_all_iso_destinations_have_four_language_names():
    assert len(COUNTRIES) == 249 and len({row["code"] for row in COUNTRIES}) == 249
    for locale in ("fa", "en", "ar", "tr"):
        assert len(list_countries(locale)) == 249
        assert all(
            row["name"] and row["name"] != row["code"] for row in list_countries(locale)
        )


@pytest.mark.parametrize("country", ["JP", "BR", "ZA", "NZ", "ID", "KE"])
def test_destination_outside_old_curated_list_requires_manual_review(country):
    assert Sale("wholesale", country).review
    assert Sale("retail", country).currency == "USD"
    assert is_valid_location(country, "User supplied region", "User supplied city")
    assert not is_valid_location(country, "", "")
    assert not is_valid_location("ZZ", "region", "city")
