import pytest
from pydantic import ValidationError

from app.schemas.common import PackageDetails
from app.services.media import ReviewedMedia
from app.services.publications import Content, default_content


def fixture(**overrides):
    return {"kind": "video", "path": "/media/product/qa-video.mp4", "poster": "/media/product/qa-poster.webp", "alt": dict.fromkeys(("fa", "en", "ar", "tr"), "QA fixture only"), "classification": "illustrative", "source": "Synthetic test fixture", "credited_to": "QA", "license": "Test only; no product authenticity claim", "rights_confirmed": True, **overrides}


def test_reviewed_media_is_versioned_with_publication():
    content = Content(**{**default_content(), "media": [fixture()]})
    assert content.media[0].classification == "illustrative"
    assert content.model_dump(mode="json")["media"][0]["rights_confirmed"] is True


@pytest.mark.parametrize("change", [
    {"path": "https://tracker.example.com/video.mp4"}, {"path": "/media/product/../../secret.mp4"},
    {"poster": ""}, {"poster": "/media/product/poster.svg"}, {"rights_confirmed": False},
    {"alt": {"fa": "فقط یک زبان"}}, {"license": ""}, {"classification": "unreviewed"},
])
def test_unreviewed_remote_or_incomplete_media_is_rejected(change):
    with pytest.raises(ValidationError):
        ReviewedMedia(**fixture(**change))


def test_package_reference_weights_are_consistent():
    PackageDetails(net_weight_g=1000, tare_g=100, gross_weight_g=1100)
    for gross in (900, 1200):
        with pytest.raises(ValidationError):
            PackageDetails(net_weight_g=1000, tare_g=100, gross_weight_g=gross)
