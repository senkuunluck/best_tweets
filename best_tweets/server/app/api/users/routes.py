from typing import Annotated
from fastapi import APIRouter, Depends, Header, HTTPException
from sqlalchemy import select, delete, insert
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from server.app.db.database import get_session
from server.app.db.models import User, integration_followers
from server.app.api.users.schemas import UserResponseWrapper


router = APIRouter(
    prefix="/api/users",
    tags=["Users"],
)


@router.get("/me", response_model=UserResponseWrapper)
async def get_user(
    api_key: Annotated[str, Header()] = "test",
    session: AsyncSession = Depends(get_session)):
    result = await session.execute(
        select(User)
        .options(
            selectinload(User.followers),
            selectinload(User.following),
        )
        .where(User.user_key == api_key)
    )
    user = result.scalars().first()
    if not user:
        from fastapi import HTTPException, status
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return {
        "result": True,
        "user": user
    }


@router.get("/{id}", response_model=UserResponseWrapper)
async def get_user_by_id(id: int,
                         session: AsyncSession = Depends(get_session)):
    result = await session.execute(select(User)
        .options(
            selectinload(User.followers),
            selectinload(User.following),
        )
        .where(User.id == id))
    user = result.scalars().first()
    return {
        "result": True,
        "user": user
    }


@router.post("/{id}/follow")
async def follow(
    id: int,
    api_key: Annotated[str, Header()] = "test",
    session: AsyncSession = Depends(get_session)):
    user = await session.scalar(
        select(User).where(User.user_key == api_key)
    )

    user_to_follow = await session.scalar(
        select(User).where(User.id == id)
    )

    if not user or not user_to_follow:
        raise HTTPException(status_code=404)

    if user.id == user_to_follow.id:
        raise HTTPException(status_code=400, detail="Cannot follow yourself")

    stmt = (
        select(1)
        .select_from(integration_followers)
        .where(
            integration_followers.c.follower_id == user.id,
            integration_followers.c.followed_id == user_to_follow.id,
        )
        .limit(1)
    )

    exists = await session.scalar(stmt) is not None

    if exists:
        return {"result": "already following"}

    await session.execute(
        insert(integration_followers).values(
            follower_id=user.id,
            followed_id=user_to_follow.id,
        )
    )

    await session.commit()
    return {"result": True}


@router.delete("/{id}/follow")
async def unfollow(id: int,
    api_key: Annotated[str, Header()] = "test",
    session: AsyncSession = Depends(get_session)):
    user = await session.scalar(
        select(User).where(User.user_key == api_key)
    )

    user_to_unfollow = await session.scalar(
        select(User).where(User.id == id)
    )

    if not user or not user_to_unfollow:
        raise HTTPException(status_code=404)

    stmt = (
        select(1)
        .select_from(integration_followers)
        .where(
            integration_followers.c.follower_id == user.id,
            integration_followers.c.followed_id == user_to_unfollow.id,
        )
        .limit(1)
    )

    exists = await session.scalar(stmt) is not None

    if not exists:
        return {"result": "already unfollowing"}

    await session.execute(
        delete(integration_followers).where(
            integration_followers.c.follower_id == user.id,
            integration_followers.c.followed_id == user_to_unfollow.id
        )
    )
    await session.commit()
    return {"result": True}