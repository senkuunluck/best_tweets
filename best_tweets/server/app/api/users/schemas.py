from typing import List
from pydantic import BaseModel


class UserBase(BaseModel):
    id: int
    name: str

class UserResponse(UserBase):
    followers: List[UserBase] = []
    following: List[UserBase] = []

    class Config:
        from_attributes = True


class UserResponseWrapper(BaseModel):
    result: bool
    user: UserResponse
