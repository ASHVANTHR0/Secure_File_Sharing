import asyncio
from sqlalchemy.future import select
from app.db.session import AsyncSessionLocal
from app.models.user import User

async def main():
    async with AsyncSessionLocal() as db:
        result = await db.execute(select(User.id, User.username, User.hashed_password, User.role))
        rows = result.all()

    print(f"{'ID':<5} {'Username':<20} {'Role':<8} {'Hashed Password'}")
    print("-" * 90)
    for row in rows:
        print(f"{row.id:<5} {row.username:<20} {row.role:<8} {row.hashed_password}")

asyncio.run(main())
