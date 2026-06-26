from pydantic import BaseModel


class AddressCreate(BaseModel):
    province: str
    city: str
    district: str
    street: str | None = None
    detail: str | None = None


class AddressUpdate(BaseModel):
    province: str | None = None
    city: str | None = None
    district: str | None = None
    street: str | None = None
    detail: str | None = None


class AddressResponse(BaseModel):
    id: int
    user_id: int
    province: str
    city: str
    district: str
    street: str | None
    detail: str | None
    created_at: str

    class Config:
        orm_mode = True
