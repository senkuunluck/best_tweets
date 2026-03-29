from typing import List
from pydantic import BaseModel
from server.app.api.users.schemas import UserBase
from server.app.api.medias.schemas import MediaIn, MediaOut

class TweetBaseIn(BaseModel):
    content: str
    tweet_media_ids: List[MediaIn] | None = None


class TweetOutResponse(BaseModel):
    id: int
    content: str
    attachments: List[MediaOut]
    author: UserBase
    likes: List[UserBase] = []


class AllTweetsOutResponse(BaseModel):
    result: bool
    tweets: List[TweetOutResponse]