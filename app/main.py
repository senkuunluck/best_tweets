from contextlib import asynccontextmanager
from typing import Annotated
from sqlalchemy import select, insert, delete
from fastapi import FastAPI, Header, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from app.models import User, Base, integration_followers, Tweets, integration_likes
from app.schemas import TweetBaseIn, TweetOutWrapper, UserResponseWrapper, AllTweetsOutResponse
from app.database import engine, get_session
import asyncio
from fastapi.staticfiles import StaticFiles
from pathlib import Path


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


@app.post('/api/tweets', response_model=TweetOutWrapper)
async def tweets(tweet_data: TweetBaseIn, api_key: Annotated[str, Header()] = 'test',
    session: AsyncSession = Depends(get_session)):
    user = await session.scalar(
        select(User).where(User.user_key == api_key)
    )
    new_tweet = Tweets(content=tweet_data.content, author_id=user.id)
    session.add(new_tweet)
    await session.commit()
    return {
        'result': True,
        'tweet': new_tweet
    }


@app.post('/api/medias')
async def medias(media):
    pass


@app.delete('/api/tweets/{id}')
async def delete_tweets(id: int, api_key: Annotated[str, Header()] = 'test',
    session: AsyncSession = Depends(get_session)):
    user = await session.scalar(
        select(User).where(User.user_key == api_key)
    )
    tweet = await session.scalar(select(Tweets).where(Tweets.id == id))

    if not user:
        raise HTTPException(status_code=404, detail='No such user')

    if not tweet:
        raise HTTPException(status_code=404, detail='No such tweet')

    if user.id == tweet.author_id:
        await session.execute(delete(Tweets).where(Tweets.id == id, Tweets.author_id == user.id))
        await session.commit()
    else:
        raise HTTPException(status_code=400, detail="Cannot delete another user's tweet.")

    return {'result': True}


@app.get('/api/tweets', response_model=AllTweetsOutResponse)
async def get_tweets(session: AsyncSession = Depends(get_session)):
    result = await session.execute(select(Tweets).options(
        selectinload(Tweets.author),
        selectinload(Tweets.likes)
    ))
    all_tweets = result.scalars().all()
    return {'result': True,
            'tweets': all_tweets}


@app.post('/api/tweets/{id}/likes')
async def like_tweets(id: int, api_key: Annotated[str, Header()] = 'test',
    session: AsyncSession = Depends(get_session)):
    user = await session.scalar(select(User).where(User.user_key == api_key))
    tweet = await session.scalar(select(Tweets).where(Tweets.id == id))

    if not user:
        raise HTTPException(status_code=404, detail='No such user')

    if not tweet:
        raise HTTPException(status_code=404, detail='No such tweet')

    stmt = (
        select(1)
        .select_from(integration_likes)
        .where(
            integration_likes.c.user_id == user.id,
            integration_likes.c.tweet_id == tweet.id,
        )
        .limit(1)
    )

    exists = await session.scalar(stmt) is not None

    if exists:
        return {"result": "already liked"}

    await session.execute(
        insert(integration_likes).values(
            user_id=user.id,
            tweet_id=tweet.id,
        )
    )

    await session.commit()
    return {"result": True}



@app.delete('/api/tweets/{id}/likes')
async def unlike_tweets(id: int, api_key: Annotated[str, Header()] = 'test',
    session: AsyncSession = Depends(get_session)):
    user = await session.scalar(select(User).where(User.user_key == api_key))
    tweet = await session.scalar(select(Tweets).where(Tweets.id == id))

    if not user:
        raise HTTPException(status_code=404, detail='No such user')

    if not tweet:
        raise HTTPException(status_code=404, detail='No such tweet')

    stmt = (
        select(1)
        .select_from(integration_likes)
        .where(
            integration_likes.c.user_id == user.id,
            integration_likes.c.tweet_id == tweet.id,
        )
        .limit(1)
    )

    exists = await session.scalar(stmt) is not None

    if not exists:
        return {"result": "You didn't like this tweet."}

    await session.execute(
        delete(integration_likes).where(
            integration_likes.c.user_id == user.id,
            integration_likes.c.tweet_id == tweet.id
        )
    )

    await session.commit()
    return {"result": True}



@app.post('/api/users/{id}/follow')
async def follow(
    id: int,
    api_key: Annotated[str, Header()] = 'test',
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


@app.delete('/api/users/{id}/follow')
async def unfollow(id: int,
    api_key: Annotated[str, Header()] = 'test',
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


@app.get('/api/users/me', response_model=UserResponseWrapper)
async def get_user(
    api_key: Annotated[str, Header()] = 'test',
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
    return {
        "result": True,
        "user": user
    }


@app.get('/api/users/{id}', response_model=UserResponseWrapper)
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
