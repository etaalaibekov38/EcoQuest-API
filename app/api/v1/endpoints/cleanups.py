from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.db.session import get_db
from app.models.cleanup import Cleanup
from app.models.zone import Zone
from app.models.team import Team
from app.models.user import User
from app.schemas.zone import CleanupCreate, CleanupOut
from app.api.deps import get_current_user

router = APIRouter(prefix="/cleanups", tags=["cleanups"])

POINTS_PER_KG = 10
POINTS_PER_PARTICIPANT = 5
BONUS_FIRST_PIXEL = 500


def calculate_points(trash_kg: float, participants: int) -> int:
    return int(trash_kg * POINTS_PER_KG + participants * POINTS_PER_PARTICIPANT)


@router.post("", response_model=CleanupOut, status_code=201)
async def report_cleanup(
    data: CleanupCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if not current_user.team_id:
        raise HTTPException(status_code=400, detail="Вы не состоите в команде")

    # Проверяем зону
    result = await db.execute(select(Zone).where(Zone.id == data.zone_id))
    zone = result.scalar_one_or_none()
    if not zone:
        raise HTTPException(status_code=404, detail="Зона не найдена")
    if zone.is_cleaned:
        raise HTTPException(status_code=400, detail="Зона уже очищена")

    # Начисляем очки
    points = calculate_points(data.trash_kg, data.participants_count)

    # Первый пиксель у пользователя — бонус
    if not current_user.badge_first_pixel:
        points += BONUS_FIRST_PIXEL
        current_user.badge_first_pixel = True

    cleanup = Cleanup(
        zone_id=data.zone_id,
        team_id=current_user.team_id,
        user_id=current_user.id,
        trash_kg=data.trash_kg,
        participants_count=data.participants_count,
        points_earned=points,
        notes=data.notes,
    )
    db.add(cleanup)

    # Отмечаем зону как очищенную
    zone.is_cleaned = True
    zone.cleaned_at = datetime.utcnow()

    # Обновляем статистику команды
    team_result = await db.execute(select(Team).where(Team.id == current_user.team_id))
    team = team_result.scalar_one()
    team.total_points += points
    team.zones_cleaned += 1

    # Обновляем очки пользователя
    current_user.total_points += points

    await db.commit()
    await db.refresh(cleanup)
    return cleanup


@router.get("", response_model=list[CleanupOut])
async def list_cleanups(
    team_id: int | None = None,
    zone_id: int | None = None,
    limit: int = 50,
    db: AsyncSession = Depends(get_db),
):
    q = select(Cleanup).order_by(Cleanup.completed_at.desc()).limit(limit)
    if team_id:
        q = q.where(Cleanup.team_id == team_id)
    if zone_id:
        q = q.where(Cleanup.zone_id == zone_id)
    result = await db.execute(q)
    return result.scalars().all()
