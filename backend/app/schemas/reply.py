from pydantic import BaseModel


class ReplyCreate(BaseModel):
    content: str
    is_anonymous: bool = False
    sender_name: str | None = None


class ReplyResponse(BaseModel):
    id: int
    blessing_id: int
    user_id: int
    content: str
    is_anonymous: bool
    sender_name: str | None
    created_at: str

    class Config:
        orm_mode = True
