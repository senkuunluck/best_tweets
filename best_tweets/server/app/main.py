import os
from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI, Request, HTTPException
from starlette.staticfiles import StaticFiles
from fastapi.responses import JSONResponse
from server.app.db.models import Base
from server.app.db.database import engine
from server.app.api.tweets.routes import router as tweets_router
from server.app.api.users.routes import router as users_router
from server.app.api.medias.routes import router as medias_router
from server.app.db.init_data import create_test_user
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


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "result": False,
            "error_type": "HTTPException",
            "error_message": exc.detail,
        },
    )


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={
            "result": False,
            "error_type": type(exc).__name__,
            "error_message": str(exc),
        },
    )

@app.on_event("startup")
async def startup():
    await create_test_user()


app.include_router(tweets_router)
app.include_router(users_router)
app.include_router(medias_router)

os.makedirs("media", exist_ok=True)
app.mount("/media", StaticFiles(directory='media'), name="media")