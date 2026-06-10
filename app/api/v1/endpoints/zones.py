from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.db.session import get_db
from app.models.zone import Zone
from app.models.user import User
from app.schemas.zone import ZoneCreate, ZoneOut
from app.api.deps import get_current_user

router = APIRouter(prefix="/zones", tags=["zones"])


@router.post("", response_model=ZoneOut, status_code=201)
async def create_zone(
    data: ZoneCreate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),  # требуется авторизация
):
    zone = Zone(**data.model_dump())
    db.add(zone)
    await db.commit()
    await db.refresh(zone)
    return zone


@router.get("", response_model=list[ZoneOut])
async def list_zones(
    is_cleaned: bool | None = None,
    district: str | None = None,
    db: AsyncSession = Depends(get_db),
):
    q = select(Zone)
    if is_cleaned is not None:
        q = q.where(Zone.is_cleaned == is_cleaned)
    if district:
        q = q.where(Zone.district == district)
    result = await db.execute(q)
    return result.scalars().all()


@router.get("/{zone_id}", response_model=ZoneOut)
async def get_zone(zone_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Zone).where(Zone.id == zone_id))
    zone = result.scalar_one_or_none()
    if not zone:
        raise HTTPException(status_code=404, detail="Зона не найдена")
    return zone
