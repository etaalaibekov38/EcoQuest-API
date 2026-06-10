from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.orm import selectinload

from app.db.session import get_db
from app.models.team import Team
from app.models.user import User
from app.schemas.team import TeamCreate, TeamOut, TeamShort
from app.api.deps import get_current_user

router = APIRouter(prefix="/teams", tags=["teams"])


@router.post("", response_model=TeamOut, status_code=201)
async def create_team(
    data: TeamCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.team_id:
        raise HTTPException(status_code=400, detail="Вы уже состоите в команде")

    result = await db.execute(select(Team).where(Team.name == data.name))
    if result.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Команда с таким именем уже существует")

    team = Team(
        name=data.name,
        emoji=data.emoji,
        district=data.district,
        max_members=data.max_members,
        owner_id=current_user.id,
    )
    db.add(team)
    await db.flush()

    current_user.team_id = team.id
    await db.commit()
    await db.refresh(team)

    result = await db.execute(
        select(Team).options(selectinload(Team.members)).where(Team.id == team.id)
    )
    return result.scalar_one()


@router.get("", response_model=list[TeamShort])
async def list_teams(
    open_only: bool = False,
    district: str | None = None,
    db: AsyncSession = Depends(get_db),
):
    q = select(Team)
    if open_only:
        q = q.where(Team.is_open == True)  # noqa
    if district:
        q = q.where(Team.district == district)
    q = q.order_by(Team.total_points.desc())

    result = await db.execute(q)
    teams = result.scalars().all()

    # Считаем количество участников отдельным запросом
    output = []
    for team in teams:
        count_result = await db.execute(
            select(func.count()).where(User.team_id == team.id)
        )
        count = count_result.scalar()
        output.append(TeamShort(
            id=team.id,
            name=team.name,
            emoji=team.emoji,
            district=team.district,
            total_points=team.total_points,
            zones_cleaned=team.zones_cleaned,
            member_count=count,
            is_open=team.is_open,
        ))
    return output


@router.get("/{team_id}", response_model=TeamOut)
async def get_team(team_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Team).options(selectinload(Team.members)).where(Team.id == team_id)
    )
    team = result.scalar_one_or_none()
    if not team:
        raise HTTPException(status_code=404, detail="Команда не найдена")
    return team


@router.post("/{team_id}/join", response_model=dict)
async def join_team(
    team_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.team_id:
        raise HTTPException(status_code=400, detail="Вы уже состоите в команде")

    result = await db.execute(select(Team).where(Team.id == team_id))
    team = result.scalar_one_or_none()
    if not team:
        raise HTTPException(status_code=404, detail="Команда не найдена")
    if not team.is_open:
        raise HTTPException(status_code=403, detail="Команда закрыта для вступления")

    count_result = await db.execute(
        select(func.count()).where(User.team_id == team_id)
    )
    if count_result.scalar() >= team.max_members:
        raise HTTPException(status_code=400, detail="Команда заполнена")

    current_user.team_id = team_id
    await db.commit()
    return {"message": f"Вы вступили в команду {team.emoji} {team.name}"}


@router.post("/{team_id}/leave", response_model=dict)
async def leave_team(
    team_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.team_id != team_id:
        raise HTTPException(status_code=400, detail="Вы не состоите в этой команде")

    result = await db.execute(select(Team).where(Team.id == team_id))
    team = result.scalar_one_or_none()
    if team and team.owner_id == current_user.id:
        raise HTTPException(status_code=400, detail="Владелец не может покинуть команду")

    current_user.team_id = None
    await db.commit()
    return {"message": "Вы покинули команду"}
