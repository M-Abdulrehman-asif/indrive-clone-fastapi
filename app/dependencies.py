from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from typing import Annotated
import logging

from app.database_handler import DatabaseHandler
from app.config import settings
from app import models
from app.schemas import TokenData

logger = logging.getLogger(__name__)

db_handler = None

def get_db_handler():
    global db_handler
    if db_handler is None:
        try:
            db_handler = DatabaseHandler(settings.DB_NAME)
            db_handler.create_db()
            db_handler.connect_db()
            logger.info("Database handler initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize database handler: {e}")
            raise
    return db_handler

async def get_db() -> AsyncSession:
    handler = get_db_handler()
    if not handler.async_session_factory:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Database not connected"
        )
    session = handler.async_session_factory()
    try:
        yield session
    except HTTPException:
        await session.rollback()
        raise
    except Exception as e:
        logger.error(f"Database session error: {repr(e)}")
        await session.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Database error"
        )
    finally:
        await session.close()

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/token")

async def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)],
    db: AsyncSession = Depends(get_db)
):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM]
        )
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
        token_data = TokenData(username=username)
    except JWTError:
        raise credentials_exception

    try:
        result = await db.execute(
            select(models.User).where(
                models.User.username == token_data.username,
                models.User.is_active == True
            )
        )
        user = result.scalar_one_or_none()
        if user is None:
            raise credentials_exception
        return user
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching user: {repr(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Database error fetching user"
        )

async def get_current_driver(
    current_user: Annotated[models.User, Depends(get_current_user)]
):
    if current_user.user_type != "driver":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only drivers can perform this action"
        )
    return current_user

async def get_current_rider(
    current_user: Annotated[models.User, Depends(get_current_user)]
):
    if current_user.user_type != "rider":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only riders can perform this action"
        )
    return current_user
