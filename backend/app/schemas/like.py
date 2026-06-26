from pydantic import BaseModel


class LikeResponse(BaseModel):
    id: int
    blessing_id: int
    user_id: int
    created_at: str

    class Config:
        orm_mode = True
