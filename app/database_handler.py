import os
import logging
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.exc import OperationalError, SQLAlchemyError

load_dotenv()

logger = logging.getLogger(__name__)

Base = declarative_base()

class DatabaseHandler:
    def __init__(self, db_name: str):
        if not db_name:
            raise ValueError("Database name required")
        self.db_name = db_name
        self.user = os.getenv("DB_USER")
        self.password = os.getenv("DB_PASSWORD")
        self.host = os.getenv("DB_HOST", "localhost")
        self.port = os.getenv("DB_PORT", "5432")

        missing_vars = []
        if not self.user:
            missing_vars.append("DB_USER")
        if not self.password:
            missing_vars.append("DB_PASSWORD")
        if not self.host:
            missing_vars.append("DB_HOST")
        if not self.port:
            missing_vars.append("DB_PORT")
        if missing_vars:
            raise ValueError(f"Missing required environment variables: {', '.join(missing_vars)}")

        self.async_url = f"postgresql+asyncpg://{self.user}:{self.password}@{self.host}:{self.port}/{self.db_name}"
        self.sync_url = f"postgresql+psycopg2://{self.user}:{self.password}@{self.host}:{self.port}/{self.db_name}"
        self.admin_url = f"postgresql+psycopg2://{self.user}:{self.password}@{self.host}:{self.port}/postgres"

        self.async_engine = None
        self.sync_engine = None
        self.async_session_factory = None

    def create_db(self):
        try:
            admin_engine = create_engine(self.admin_url, isolation_level="AUTOCOMMIT")
            with admin_engine.connect() as conn:
                exists = conn.execute(
                    text("SELECT 1 FROM pg_database WHERE datname = :dbname"),
                    {"dbname": self.db_name}
                ).first()
                if not exists:
                    conn.execute(text(f"CREATE DATABASE {self.db_name}"))
        except OperationalError as e:
            raise ConnectionError("Database connection failed: " + str(e))

    def connect_db(self):
        try:
            self.sync_engine = create_engine(self.sync_url, pool_size=10, max_overflow=20)
            self.async_engine = create_async_engine(self.async_url, echo=False, pool_pre_ping=True)
            self.async_session_factory = sessionmaker(
                self.async_engine,
                class_=AsyncSession,
                expire_on_commit=False,
                autoflush=False
            )
        except OperationalError as e:
            raise ConnectionError("Database connection error: " + str(e))

    async def init_db(self):
        if not self.sync_engine:
            raise Exception("Database not connected. Call connect_db() first.")
        Base.metadata.create_all(self.sync_engine)

    def disconnect_db(self):
        if self.sync_engine:
            self.sync_engine.dispose()
        if self.async_engine:
            self.async_engine.dispose()
        self.sync_engine = None
        self.async_engine = None
        self.async_session_factory = None

    async def get_async_session(self):
        if not self.async_session_factory:
            raise Exception("Database not connected. Call connect_db() first.")
        session = self.async_session_factory()
        try:
            yield session
        finally:
            await session.close()
