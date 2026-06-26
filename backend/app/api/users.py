from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.auth import get_current_user
from app.db.models.user import User
from app.db.session import get_db
from app.schemas.user import UserResponse, UserUpdate

router = APIRouter(prefix="/api/users", tags=["users"])


@router.get("/me", response_model=UserResponse)
async def get_user_info(user: User = Depends(get_current_user)):
    return user


@router.put("/me", response_model=UserResponse)
async def update_user_info(
    update_data: UserUpdate,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if update_data.nickname is not None:
        user.nickname = update_data.nickname
    if update_data.avatar is not None:
        user.avatar = update_data.avatar
    if update_data.phone is not None:
        user.phone = update_data.phone

    await db.commit()
    await db.refresh(user)
    return user
