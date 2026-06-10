from fastapi import APIRouter
from app.api.v1.endpoints import auth, teams, zones, cleanups, leaderboard

api_router = APIRouter(prefix="/api/v1")

api_router.include_router(auth.router)
api_router.include_router(teams.router)
api_router.include_router(zones.router)
api_router.include_router(cleanups.router)
api_router.include_router(leaderboard.router)
