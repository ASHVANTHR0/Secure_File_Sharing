import asyncio
from backend.app.db.session import engine
from backend.app.models.base import Base
from backend.app.models.user import User
from backend.app.models.file import File, Share

async def init_db():
    async with engine.begin() as conn:
        # Import all models here to ensure they are registered with Base.metadata
        await conn.run_sync(Base.metadata.create_all)

if __name__ == "__main__":
    asyncio.run(init_db())
