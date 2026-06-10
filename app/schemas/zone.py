from datetime import datetime
from pydantic import BaseModel, Field
from typing import Optional


class ZoneCreate(BaseModel):
    name: str = Field(..., min_length=3, max_length=200)
    district: str = Field(..., min_length=2, max_length=100)
    latitude: float = Field(..., ge=39.0, le=44.0)   # Кыргызстан
    longitude: float = Field(..., ge=68.0, le=81.0)
    pollution_level: int = Field(default=5, ge=1, le=10)


class ZoneOut(BaseModel):
    id: int
    name: str
    district: str
    latitude: float
    longitude: float
    is_cleaned: bool
    pollution_level: int
    created_at: datetime
    cleaned_at: Optional[datetime]

    model_config = {"from_attributes": True}


class CleanupCreate(BaseModel):
    zone_id: int
    trash_kg: float = Field(..., ge=0.0, le=10000.0)
    participants_count: int = Field(..., ge=1, le=1000)
    notes: Optional[str] = Field(None, max_length=500)


class CleanupOut(BaseModel):
    id: int
    zone_id: int
    team_id: int
    user_id: int
    trash_kg: float
    participants_count: int
    points_earned: int
    notes: Optional[str]
    completed_at: datetime

    model_config = {"from_attributes": True}


class StatsOut(BaseModel):
    pixels_cleaned: int
    active_teams: int
    trash_kg_total: float
    cities_count: int
    season_name: str
    days_left: int
