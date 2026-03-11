import os
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv

load_dotenv()

username = os.getenv("PG_USERNAME")
password = os.getenv("PG_PASSWORD")
database = os.getenv("PG_DATABASE")
host = os.getenv("PG_HOST")
port = os.getenv("PG_PORT")

conn_str = f'postgresql+asyncpg://{username}:{password}@{host}:{port}/{database}'

engine = create_async_engine(conn_str)
async_session = sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)

async def get_db():
    async with async_session() as session:
        yield session
        
