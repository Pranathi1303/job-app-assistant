"""
MongoDB connection using Motor (async driver).
"""
from motor.motor_asyncio import AsyncIOMotorClient
from app.config import settings

client: AsyncIOMotorClient = AsyncIOMotorClient(settings.mongodb_url)
db = client[settings.mongodb_db_name]
sessions_collection = db["sessions"]


async def ping_database() -> bool:
    """Used at startup to confirm MongoDB is reachable."""
    try:
        await client.admin.command("ping")
        return True
    except Exception as e:
        print(f"MongoDB connection failed: {e}")
        return False
