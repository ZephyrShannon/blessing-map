from pydantic import BaseModel


class UserCreate(BaseModel):
    openid: str
    nickname: str | None = None
    avatar: str | None = None


class UserUpdate(BaseModel):
    nickname: str | None = None
    avatar: str | None = None
    phone: str | None = None


class UserRegister(BaseModel):
    email: str
    password: str
    nickname: str | None = None


class UserLogin(BaseModel):
    email: str
    password: str


class UserResponse(BaseModel):
    id: int
    openid: str | None
    email: str | None
    nickname: str | None
    avatar: str | None
    phone: str | None
    is_active: bool
    email_verified: bool
    created_at: str

    class Config:
        from_attributes = True
