from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.db.session import get_db
from app.models.team import Team
from app.models.zone import Zone
from app.models.cleanup import Cleanup
from app.models.user import User
from app.schemas.team import TeamShort, TeamLeaderboard
from app.schemas.zone import StatsOut
from app.core.config import settings

router = APIRouter(prefix="/leaderboard", tags=["leaderboard"])


@router.get("", response_model=list[TeamLeaderboard])
async def get_leaderboard(limit: int = 20, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Team).order_by(Team.total_points.desc()).limit(limit)
    )
    teams = result.scalars().all()

    output = []
    for rank, team in enumerate(teams, start=1):
        count_result = await db.execute(
            select(func.count()).where(User.team_id == team.id)
        )
        count = count_result.scalar()
        output.append(TeamLeaderboard(
            rank=rank,
            team=TeamShort(
                id=team.id,
                name=team.name,
                emoji=team.emoji,
                district=team.district,
                total_points=team.total_points,
                zones_cleaned=team.zones_cleaned,
                member_count=count,
                is_open=team.is_open,
            ),
        ))
    return output


@router.get("/stats", response_model=StatsOut)
async def get_stats(db: AsyncSession = Depends(get_db)):
    zones_cleaned = await db.scalar(
        select(func.count()).where(Zone.is_cleaned == True)  # noqa
    )
    active_teams = await db.scalar(select(func.count(Team.id)))
    trash_total = await db.scalar(select(func.sum(Cleanup.trash_kg))) or 0.0
    cities = await db.scalar(select(func.count(func.distinct(Team.district))))

    return StatsOut(
        pixels_cleaned=zones_cleaned or 0,
        active_teams=active_teams or 0,
        trash_kg_total=round(trash_total, 1),
        cities_count=cities or 0,
        season_name=settings.SEASON_NAME,
        days_left=settings.SEASON_DAYS_LEFT,
    )
