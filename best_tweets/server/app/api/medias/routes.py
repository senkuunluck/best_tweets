import shutil
from typing import Annotated
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import APIRouter, UploadFile, File, Header, Depends
from server.app.db.database import get_session
from server.app.db.models import Media


router = APIRouter(
    prefix="/api/medias",
    tags=["Medias"],
)


@router.post("")
async def media(upload_file: UploadFile = File(...),
                api_key: Annotated[str, Header()] = "test",
                session: AsyncSession = Depends(get_session)
    ):
    upload_file.filename = upload_file.filename.lower()
    path = f'media/{upload_file.filename}'

    with open(path, 'wb+') as buffer:
        shutil.copyfileobj(upload_file.file, buffer)

    media: Media = Media(path=path)
    session.add(media)
    await session.commit()

    return {
        "result": True,
        "media_id": media.id,
    }