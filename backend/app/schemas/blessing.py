from pydantic import BaseModel


class BlessingCreate(BaseModel):
    content: str
    is_anonymous: bool = False
    sender_name: str | None = None


class BlessingResponse(BaseModel):
    id: int
    person_id: int
    user_id: int
    content: str
    is_anonymous: bool
    sender_name: str | None
    created_at: str
    like_count: int = 0
    reply_count: int = 0
    is_liked: bool = False

    class Config:
        orm_mode = True
