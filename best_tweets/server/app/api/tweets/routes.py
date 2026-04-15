from typing import Annotated
from fastapi import APIRouter, Depends, Header, HTTPException
from sqlalchemy import select, delete, insert, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from server.app.db.database import get_session
from server.app.db.models import User, Tweets, integration_likes, Media
from server.app.api.tweets.schemas import TweetBaseIn, AllTweetsOutResponse


router = APIRouter(
    prefix="/api/tweets",
    tags=["Tweets"],
)


@router.post("")
async def tweets(tweet_data: TweetBaseIn, api_key: Annotated[str, Header()] = "test",
    session: AsyncSession = Depends(get_session)):
    user = await session.scalar(
        select(User).where(User.user_key == api_key)
    )
    new_tweet = Tweets(content=tweet_data.content, author_id=user.id)
    session.add(new_tweet)
    await session.flush()
    if tweet_data.tweet_media_ids:
        for file in tweet_data.tweet_media_ids:
            try:
                await session.execute(update(Media).where(Media.id == file.id).values(tweet_id=new_tweet.id))
            except:
                raise HTTPException(status_code=404, detail="No such media")
        await session.commit()

    return {
        "result": True,
        "tweet": new_tweet.id
    }


@router.delete("/{tweet_id}")
async def delete_tweets(tweet_id: int, api_key: Annotated[str, Header()] = "test",
    session: AsyncSession = Depends(get_session)):
    user = await session.scalar(
        select(User).where(User.user_key == api_key)
    )
    tweet = await session.scalar(select(Tweets).where(Tweets.id == tweet_id))

    if not user:
        raise HTTPException(status_code=404, detail="No such user")

    if not tweet:
        raise HTTPException(status_code=404, detail="No such tweet")

    if user.id == tweet.author_id:
        await session.execute(delete(Tweets).where(Tweets.id == tweet_id, Tweets.author_id == user.id))
        await session.commit()
    else:
        raise HTTPException(status_code=400, detail="Cannot delete another user's tweet.")

    return {"result": True}


@router.get("", response_model=AllTweetsOutResponse)
async def get_tweets(session: AsyncSession = Depends(get_session)):
    result = await session.execute(select(Tweets).options(
        selectinload(Tweets.author),
        selectinload(Tweets.likes),
        selectinload(Tweets.attachments)
    ))
    all_tweets = result.scalars().all()
    return {"result": True,
            "tweets": all_tweets}


@router.post("/{id}/likes")
async def like_tweets(id: int, api_key: Annotated[str, Header()] = "test",
    session: AsyncSession = Depends(get_session)):
    user = await session.scalar(select(User).where(User.user_key == api_key))
    tweet = await session.scalar(select(Tweets).where(Tweets.id == id))

    if not user:
        raise HTTPException(status_code=404, detail="No such user")

    if not tweet:
        raise HTTPException(status_code=404, detail="No such tweet")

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


@router.delete("/{id}/likes")
async def unlike_tweets(id: int, api_key: Annotated[str, Header()] = "test",
    session: AsyncSession = Depends(get_session)):
    user = await session.scalar(select(User).where(User.user_key == api_key))
    tweet = await session.scalar(select(Tweets).where(Tweets.id == id))

    if not user:
        raise HTTPException(status_code=404, detail="No such user")

    if not tweet:
        raise HTTPException(status_code=404, detail="No such tweet")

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