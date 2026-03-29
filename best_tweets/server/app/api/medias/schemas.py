from pydantic import BaseModel

class MediaIn(BaseModel):
    id: int

class MediaOut(BaseModel):
    path: str