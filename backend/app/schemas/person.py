from pydantic import BaseModel


class PersonCreate(BaseModel):
    name: str


class PersonResponse(BaseModel):
    id: int
    address_id: int
    name: str
    created_at: str

    class Config:
        orm_mode = True
