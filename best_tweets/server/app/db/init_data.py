from sqlalchemy import select
from server.app.db.database import async_session
from server.app.db.models import User


async def create_test_user():
    async with async_session() as session:

        result = await session.scalar(
            select(User).where(User.user_key == "test")
        )

        if result:
            print("Test user already exists")
            return

        test_user = User(
            name="Test User",
            user_key="test"
        )

        session.add(test_user)
        await session.commit()

        print("Test user created")