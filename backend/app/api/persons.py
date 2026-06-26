from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.api.auth import get_current_user
from app.db.models.address import Address
from app.db.models.person import Person
from app.db.models.user import User
from app.db.session import get_db
from app.schemas.person import PersonCreate, PersonResponse

router = APIRouter(prefix="/api", tags=["persons"])


@router.post("/addresses/{address_id}/persons", response_model=PersonResponse)
async def create_person(
    address_id: int,
    person_data: PersonCreate,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Address).where(Address.id == address_id, Address.user_id == user.id)
    )
    address = result.scalars().first()
    if not address:
        raise HTTPException(status_code=404, detail="地址不存在")

    person = Person(address_id=address_id, name=person_data.name)
    db.add(person)
    await db.commit()
    await db.refresh(person)
    return person


@router.get("/addresses/{address_id}/persons", response_model=list[PersonResponse])
async def get_persons(
    address_id: int,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Address).where(Address.id == address_id, Address.user_id == user.id)
    )
    address = result.scalars().first()
    if not address:
        raise HTTPException(status_code=404, detail="地址不存在")

    result = await db.execute(select(Person).where(Person.address_id == address_id))
    return result.scalars().all()


@router.delete("/persons/{person_id}")
async def delete_person(
    person_id: int,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Person).where(Person.id == person_id))
    person = result.scalars().first()
    if not person:
        raise HTTPException(status_code=404, detail="人员不存在")

    result = await db.execute(
        select(Address).where(Address.id == person.address_id, Address.user_id == user.id)
    )
    address = result.scalars().first()
    if not address:
        raise HTTPException(status_code=403, detail="无权删除")

    await db.delete(person)
    await db.commit()
    return {"message": "人员已删除"}
