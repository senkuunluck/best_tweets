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


class TweetBaseIn(BaseModel):
    content: str


class TweetResponse(BaseModel):
    id: int


class TweetOutWrapper(BaseModel):
    result: bool
    tweet: TweetResponse


class TweetOutResponse(TweetResponse):
    content: str
    # attachments: List[] = []
    author: UserBase
    likes: List[UserBase] = []


class AllTweetsOutResponse(BaseModel):
    result: bool
    tweets: List[TweetOutResponse]