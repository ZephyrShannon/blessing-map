from fastapi import APIRouter, Depends, HTTPException, Header
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import func

from app.api.auth import get_current_user
from app.db.models.address import Address
from app.db.models.blessing import Blessing
from app.db.models.like import Like
from app.db.models.person import Person
from app.db.models.reply import Reply
from app.db.models.user import User
from app.db.session import get_db
from app.schemas.blessing import BlessingCreate, BlessingResponse
from app.schemas.reply import ReplyCreate, ReplyResponse

router = APIRouter(prefix="/api", tags=["blessings"])


async def get_current_user_or_none(session_id: str = Header(None), db: AsyncSession = Depends(get_db)) -> User | None:
    if not session_id:
        return None

    from app.core.security import get_user_id_from_session
    user_id = get_user_id_from_session(session_id)
    if not user_id:
        return None

    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalars().first()

    if not user or not user.is_active:
        return None

    return user


async def get_blessing_with_counts(
    blessing: Blessing,
    user: User | None,
    db: AsyncSession,
) -> BlessingResponse:
    like_count_result = await db.execute(
        select(func.count(Like.id)).where(Like.blessing_id == blessing.id)
    )
    like_count = like_count_result.scalar() or 0

    reply_count_result = await db.execute(
        select(func.count(Reply.id)).where(Reply.blessing_id == blessing.id)
    )
    reply_count = reply_count_result.scalar() or 0

    is_liked = False
    if user:
        is_liked_result = await db.execute(
            select(Like).where(Like.blessing_id == blessing.id, Like.user_id == user.id)
        )
        is_liked = is_liked_result.scalars().first() is not None

    return BlessingResponse(
        id=blessing.id,
        person_id=blessing.person_id,
        user_id=blessing.user_id,
        content=blessing.content,
        is_anonymous=blessing.is_anonymous,
        sender_name=blessing.sender_name,
        created_at=str(blessing.created_at),
        like_count=like_count,
        reply_count=reply_count,
        is_liked=is_liked,
    )


@router.post("/persons/{person_id}/blessings", response_model=BlessingResponse)
async def create_blessing(
    person_id: int,
    blessing_data: BlessingCreate,
    user: User | None = Depends(get_current_user_or_none),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Person).where(Person.id == person_id))
    person = result.scalars().first()
    if not person:
        raise HTTPException(status_code=404, detail="人员不存在")

    blessing = Blessing(
        person_id=person_id,
        user_id=user.id if user else None,
        content=blessing_data.content,
        is_anonymous=blessing_data.is_anonymous,
        sender_name=blessing_data.sender_name if not blessing_data.is_anonymous else None,
    )
    db.add(blessing)
    await db.commit()
    await db.refresh(blessing)

    return await get_blessing_with_counts(blessing, user, db)


@router.get("/persons/{person_id}/blessings", response_model=list[BlessingResponse])
async def get_blessings(
    person_id: int,
    user: User | None = Depends(get_current_user_or_none),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Person).where(Person.id == person_id))
    person = result.scalars().first()
    if not person:
        raise HTTPException(status_code=404, detail="人员不存在")

    result = await db.execute(
        select(Blessing).where(Blessing.person_id == person_id).order_by(Blessing.created_at.desc())
    )
    blessings = result.scalars().all()

    return [await get_blessing_with_counts(b, user, db) for b in blessings]


@router.post("/blessings/{blessing_id}/like")
async def toggle_like(
    blessing_id: int,
    user: User | None = Depends(get_current_user_or_none),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Blessing).where(Blessing.id == blessing_id))
    blessing = result.scalars().first()
    if not blessing:
        raise HTTPException(status_code=404, detail="祝福语不存在")

    if not user:
        raise HTTPException(status_code=401, detail="点赞需要登录")

    result = await db.execute(
        select(Like).where(Like.blessing_id == blessing_id, Like.user_id == user.id)
    )
    like = result.scalars().first()

    if like:
        await db.delete(like)
        await db.commit()
        return {"liked": False}
    else:
        new_like = Like(blessing_id=blessing_id, user_id=user.id)
        db.add(new_like)
        await db.commit()
        return {"liked": True}


@router.post("/blessings/{blessing_id}/replies", response_model=ReplyResponse)
async def create_reply(
    blessing_id: int,
    reply_data: ReplyCreate,
    user: User | None = Depends(get_current_user_or_none),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Blessing).where(Blessing.id == blessing_id))
    blessing = result.scalars().first()
    if not blessing:
        raise HTTPException(status_code=404, detail="祝福语不存在")

    reply = Reply(
        blessing_id=blessing_id,
        user_id=user.id if user else None,
        content=reply_data.content,
        is_anonymous=reply_data.is_anonymous,
        sender_name=reply_data.sender_name if not reply_data.is_anonymous else None,
    )
    db.add(reply)
    await db.commit()
    await db.refresh(reply)
    return reply


@router.get("/blessings/{blessing_id}/replies", response_model=list[ReplyResponse])
async def get_replies(
    blessing_id: int,
    user: User | None = Depends(get_current_user_or_none),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Blessing).where(Blessing.id == blessing_id))
    blessing = result.scalars().first()
    if not blessing:
        raise HTTPException(status_code=404, detail="祝福语不存在")

    result = await db.execute(
        select(Reply).where(Reply.blessing_id == blessing_id).order_by(Reply.created_at.desc())
    )
    return result.scalars().all()