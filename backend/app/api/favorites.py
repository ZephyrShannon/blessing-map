from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import and_, delete

from app.api.auth import get_current_user
from app.db.models.favorite import Favorite
from app.db.models.user import User
from app.db.session import get_db

router = APIRouter(prefix="/api/favorites", tags=["favorites"])


@router.post("/{address_id}")
async def toggle_favorite(
    address_id: int,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Favorite).where(
            and_(Favorite.user_id == user.id, Favorite.address_id == address_id)
        )
    )
    favorite = result.scalars().first()

    if favorite:
        await db.delete(favorite)
        await db.commit()
        return {"favorited": False}
    else:
        favorite = Favorite(user_id=user.id, address_id=address_id)
        db.add(favorite)
        await db.commit()
        return {"favorited": True}


@router.get("")
async def get_favorites(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Favorite).where(Favorite.user_id == user.id)
    )
    favorites = result.scalars().all()
    return favorites


@router.get("/{address_id}/check")
async def check_favorite(
    address_id: int,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Favorite).where(
            and_(Favorite.user_id == user.id, Favorite.address_id == address_id)
        )
    )
    favorite = result.scalars().first()
    return {"favorited": favorite is not None}