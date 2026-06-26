from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import and_, or_, func

from app.api.auth import get_current_user
from app.db.models.address import Address
from app.db.models.user import User
from app.db.session import get_db
from app.schemas.address import AddressCreate, AddressResponse, AddressUpdate

router = APIRouter(prefix="/api/addresses", tags=["addresses"])


@router.post("", response_model=AddressResponse)
async def create_address(
    address_data: AddressCreate,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    address = Address(
        user_id=user.id,
        province=address_data.province,
        city=address_data.city,
        district=address_data.district,
        street=address_data.street,
        detail=address_data.detail,
    )
    db.add(address)
    await db.commit()
    await db.refresh(address)
    return address


@router.get("", response_model=list[AddressResponse])
async def get_addresses(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Address).where(Address.user_id == user.id))
    return result.scalars().all()


@router.get("/public", response_model=list[AddressResponse])
async def get_public_addresses(
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Address))
    return result.scalars().all()


@router.get("/{address_id}", response_model=AddressResponse)
async def get_address(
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
    return address


@router.put("/{address_id}", response_model=AddressResponse)
async def update_address(
    address_id: int,
    update_data: AddressUpdate,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Address).where(Address.id == address_id, Address.user_id == user.id)
    )
    address = result.scalars().first()
    if not address:
        raise HTTPException(status_code=404, detail="地址不存在")

    if update_data.province is not None:
        address.province = update_data.province
    if update_data.city is not None:
        address.city = update_data.city
    if update_data.district is not None:
        address.district = update_data.district
    if update_data.street is not None:
        address.street = update_data.street
    if update_data.detail is not None:
        address.detail = update_data.detail

    await db.commit()
    await db.refresh(address)
    return address


@router.delete("/{address_id}")
async def delete_address(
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

    await db.delete(address)
    await db.commit()
    return {"message": "地址已删除"}


@router.get("/search")
async def search_addresses(
    province: str = Query(None),
    city: str = Query(None),
    district: str = Query(None),
    keyword: str = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    conditions = []

    if province:
        conditions.append(Address.province == province)
    if city:
        conditions.append(Address.city == city)
    if district:
        conditions.append(Address.district == district)
    if keyword:
        conditions.append(
            or_(
                Address.street.contains(keyword),
                Address.detail.contains(keyword)
            )
        )

    query = select(
        Address,
        User.nickname.label('user_nickname')
    ).outerjoin(User, Address.user_id == User.id)

    if conditions:
        query = query.where(and_(*conditions))

    count_query = select(func.count()).select_from(query.subquery())
    count_result = await db.execute(count_query)
    total = count_result.scalar()

    query = query.order_by(func.length(Address.district), Address.district) \
                  .offset((page - 1) * page_size) \
                  .limit(page_size)

    result = await db.execute(query)
    rows = result.all()

    items = []
    for address, user_nickname in rows:
        address_dict = address.__dict__.copy()
        address_dict.pop('_sa_instance_state', None)
        address_dict['user_nickname'] = user_nickname
        items.append(address_dict)

    return {"items": items, "total": total}
