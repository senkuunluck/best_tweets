from sqlalchemy.orm import relationship
from server.app.db.database import Base
from sqlalchemy import Column, Integer, String, Table, ForeignKey


integration_followers = Table('integration_followers', Base.metadata,
                          Column('follower_id', ForeignKey('users.id'), primary_key=True),
                          Column('followed_id', ForeignKey('users.id'), primary_key=True))


integration_likes = Table('integration_likes', Base.metadata,
                          Column('user_id', ForeignKey('users.id'), primary_key=True),
                          Column('tweet_id', ForeignKey('tweets.id'), primary_key=True))


class User(Base):
    __tablename__ = 'users'

    id = Column(Integer, primary_key=True)
    user_key = Column(String, unique=True)
    name = Column(String)
    followers = relationship(
        'User',
        secondary=integration_followers,
        primaryjoin=id == integration_followers.c.followed_id,
        secondaryjoin=id == integration_followers.c.follower_id,
        back_populates='following',
        lazy='selectin'
    )
    following = relationship(
        'User',
        secondary=integration_followers,
        primaryjoin=id == integration_followers.c.follower_id,
        secondaryjoin=id == integration_followers.c.followed_id,
        back_populates='followers',
        lazy='selectin'
    )
    tweets = relationship('Tweets', back_populates='author')
    user_likes = relationship('Tweets', secondary=integration_likes, back_populates='likes')


class Tweets(Base):
    __tablename__ = 'tweets'
    id = Column(Integer, primary_key=True)
    content = Column(String)
    author_id = Column(ForeignKey('users.id'), nullable=False, index=True)
    author = relationship('User', back_populates='tweets')
    likes = relationship('User', secondary=integration_likes, back_populates='user_likes')
    attachments = relationship('Media', back_populates='tweet')


class Media(Base):
    __tablename__ = 'media'
    id = Column(Integer, primary_key=True)
    path = Column(String, nullable=False)
    tweet_id = Column(ForeignKey('tweets.id'))

    tweet = relationship('Tweets', back_populates='attachments')