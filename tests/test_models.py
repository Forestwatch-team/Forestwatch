import pytest
from pydantic import ValidationError
from src.validation.models import ForestLoss, FireAlert


def test_valid_forest_row_passes():
    row = ForestLoss.model_validate(
        {"region": "AUS", "country": "Australia", "year": 2020, "area_ha": 1000.5}
    )
    assert row.area_ha == 1000.5


def test_zero_area_is_rejected():
    with pytest.raises(ValidationError):
        ForestLoss.model_validate(
            {"region": "AUS", "country": "Australia", "year": 2020, "area_ha": 0}
        )


def test_fire_confidence_letter_is_converted():
    alert = FireAlert.model_validate(
        {"latitude": -33.8, "longitude": 151.2, "confidence": "h", "alert_date": "2026-10-13"}
    )
    assert alert.confidence == 90.0


def test_latitude_out_of_range_is_rejected():
    with pytest.raises(ValidationError):
        FireAlert.model_validate(
            {"latitude": 120, "longitude": 151.2, "confidence": 50, "alert_date": "2026-10-13"}
        )