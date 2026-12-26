from datetime import date

from pydantic import BaseModel, ConfigDict, Field, field_validator

CONFIDENCE_MAP = {"l": 30.0, "n": 50.0, "h": 90.0}


def parse_confidence(val):
    """Convert a FIRMS confidence value (number, or 'l'/'n'/'h') to a float."""
    try:
        return float(val)
    except (ValueError, TypeError):
        return CONFIDENCE_MAP.get(str(val).lower(), 50.0)


class ForestLoss(BaseModel):
    model_config = ConfigDict(extra="ignore", allow_inf_nan=False)

    region: str = Field(min_length=1)
    country: str = Field(min_length=1)
    year: int = Field(ge=2000, le=2100)
    area_ha: float = Field(gt=0)


class FireAlert(BaseModel):
    model_config = ConfigDict(extra="ignore", allow_inf_nan=False)

    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    confidence: float = Field(ge=0, le=100)
    alert_date: date

    @field_validator("confidence", mode="before")
    @classmethod
    def convert_confidence(cls, v):
        return parse_confidence(v)