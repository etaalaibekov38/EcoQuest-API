from datetime import datetime
from pydantic import BaseModel, Field
from typing import Optional
from app.schemas.user import UserShort


class TeamCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    emoji: str = Field(default="🌿", max_length=10)
    district: str = Field(..., min_length=2, max_length=100)
    max_members: int = Field(default=10, ge=2, le=50)


class TeamOut(BaseModel):
    id: int
    name: str
    emoji: str
    district: str
    max_members: int
    is_open: bool
    total_points: int
    zones_cleaned: int
    owner_id: int
    created_at: datetime
    members: list[UserShort] = []

    model_config = {"from_attributes": True}


class TeamShort(BaseModel):
    id: int
    name: str
    emoji: str
    district: str
    total_points: int
    zones_cleaned: int
    member_count: int
    is_open: bool

    model_config = {"from_attributes": True}


class TeamLeaderboard(BaseModel):
    rank: int
    team: TeamShort
