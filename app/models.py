"""SQLAlchemy models for the application."""
from sqlalchemy import Column, Integer, String, Float, Enum, DateTime, Boolean
from sqlalchemy.sql import func
from enum import Enum as PyEnum

from app.database_handler import Base


class RideStatus(str, PyEnum):
    """Ride status enumeration."""
    PENDING = "pending"
    ACCEPTED = "accepted"
    COMPLETED = "completed"


class User(Base):
    """User model for both riders and drivers."""
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    user_type = Column(String, nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())


class Ride(Base):
    """Ride model."""
    __tablename__ = "rides"

    id = Column(Integer, primary_key=True, index=True)
    rider_id = Column(Integer, nullable=False)
    driver_id = Column(Integer, nullable=True)
    pickup_lat = Column(Float, nullable=False)
    pickup_lon = Column(Float, nullable=False)
    dropoff_lat = Column(Float, nullable=False)
    dropoff_lon = Column(Float, nullable=False)
    price = Column(Float, nullable=False)
    status = Column(Enum(RideStatus), default=RideStatus.PENDING)
    created_at = Column(DateTime, default=func.now())
    accepted_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)