import os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from starlette.staticfiles import StaticFiles

from server.app.db.models import Base
from server.app.db.database import engine
from server.app.api.tweets.routes import router as tweets_router
from server.app.api.users.routes import router as users_router
from server.app.api.medias.routes import router as medias_router
import asyncio


@asynccontextmanager
async def lifespan(app: FastAPI):
    for _ in range(10):
        try:
            async with engine.begin() as conn:
                await conn.run_sync(Base.metadata.create_all)
            break
        except Exception:
            await asyncio.sleep(2)
    yield


app = FastAPI(lifespan=lifespan)


app.include_router(tweets_router)
app.include_router(users_router)
app.include_router(medias_router)

os.makedirs("media", exist_ok=True)
app.mount("/media", StaticFiles(directory='media'), name="media")