from fastapi import APIRouter

from src.api import auth, posts, tags, users, recommendations

api_router = APIRouter()
api_router.include_router(auth.router)
api_router.include_router(posts.router)
api_router.include_router(tags.router)
api_router.include_router(users.router)
api_router.include_router(recommendations.router)