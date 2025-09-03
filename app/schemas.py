"""Pydantic schemas for request/response validation."""
from pydantic import BaseModel, Field, validator, EmailStr
from typing import Optional, List
from enum import Enum
from datetime import datetime


class RideStatus(str, Enum):
    """Ride status enumeration for schemas."""
    PENDING = "pending"
    ACCEPTED = "accepted"
    COMPLETED = "completed"


class Coordinate(BaseModel):
    """Coordinate schema for validation."""
    lat: float = Field(..., ge=-90, le=90, description="Latitude between -90 and 90")
    lon: float = Field(..., ge=-180, le=180, description="Longitude between -180 and 180")


class RideCreate(BaseModel):
    """Schema for creating a ride."""
    pickup_lat: float = Field(..., ge=-90, le=90, description="Pickup latitude")
    pickup_lon: float = Field(..., ge=-180, le=180, description="Pickup longitude")
    dropoff_lat: float = Field(..., ge=-90, le=90, description="Dropoff latitude")
    dropoff_lon: float = Field(..., ge=-180, le=180, description="Dropoff longitude")
    price: float = Field(..., gt=0, description="Price must be positive")

    @validator('price')
    def validate_price(cls, v):
        """Validate that price is positive."""
        if v <= 0:
            raise ValueError('Price must be positive')
        return v


class RideResponse(BaseModel):
    """Schema for ride response."""
    id: int
    rider_id: int
    driver_id: Optional[int] = None
    pickup_lat: float
    pickup_lon: float
    dropoff_lat: float
    dropoff_lon: float
    price: float
    status: RideStatus
    created_at: datetime
    accepted_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None

    class Config:
        """Pydantic config."""
        from_attributes = True


class Token(BaseModel):
    """Schema for JWT token."""
    access_token: str
    refresh_token: str

class TokenData(BaseModel):
    """Schema for token data."""
    username: Optional[str] = None


class UserCreate(BaseModel):
    """Schema for user creation."""
    username: str = Field(..., min_length=3, max_length=50, description="Username must be 3-50 characters")
    email: EmailStr = Field(..., description="Valid email address required")
    password: str = Field(..., min_length=6, description="Password must be at least 6 characters")
    user_type: str = Field(..., description="User type must be 'rider' or 'driver'")

    @validator('user_type')
    def validate_user_type(cls, v):
        """Validate user type."""
        if v.lower() not in ["rider", "driver"]:
            raise ValueError('User type must be either "rider" or "driver"')
        return v.lower()


class UserResponse(BaseModel):
    """Schema for user response."""
    id: int
    username: str
    email: str
    user_type: str
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        """Pydantic config."""
        from_attributes = True


class UserLogin(BaseModel):
    """Schema for user login."""
    username: str = Field(..., description="Username required")
    password: str = Field(..., description="Password required")


class ErrorResponse(BaseModel):
    """Schema for error responses."""
    detail: str
    error_code: Optional[str] = None


class HealthCheckResponse(BaseModel):
    """Schema for health check response."""
    status: str
    timestamp: datetime
    database: str


class RideAcceptRequest(BaseModel):
    """Schema for ride acceptance request."""
    ride_id: int = Field(..., gt=0, description="Ride ID must be positive")


class RideListResponse(BaseModel):
    """Schema for list of rides response."""
    rides: List[RideResponse]
    count: int
    page: Optional[int] = None
    total_pages: Optional[int] = None


class UserListResponse(BaseModel):
    """Schema for list of users response."""
    users: List[UserResponse]
    count: int
    page: Optional[int] = None
    total_pages: Optional[int] = None


class PasswordChangeRequest(BaseModel):
    """Schema for password change request."""
    current_password: str = Field(..., description="Current password required")
    new_password: str = Field(..., min_length=6, description="New password must be at least 6 characters")


class PasswordResetRequest(BaseModel):
    """Schema for password reset request."""
    email: EmailStr = Field(..., description="Email address required")


class PasswordResetConfirm(BaseModel):
    """Schema for password reset confirmation."""
    token: str = Field(..., description="Reset token required")
    new_password: str = Field(..., min_length=6, description="New password must be at least 6 characters")


class RideUpdate(BaseModel):
    """Schema for ride update."""
    status: Optional[RideStatus] = None
    price: Optional[float] = Field(None, gt=0, description="Price must be positive")

    @validator('price')
    def validate_price(cls, v):
        """Validate that price is positive."""
        if v is not None and v <= 0:
            raise ValueError('Price must be positive')
        return v


class UserUpdate(BaseModel):
    """Schema for user update."""
    email: Optional[EmailStr] = None
    is_active: Optional[bool] = None


class StatsResponse(BaseModel):
    """Schema for statistics response."""
    total_rides: int
    pending_rides: int
    accepted_rides: int
    completed_rides: int
    total_users: int
    total_riders: int
    total_drivers: int
    average_ride_price: float
    total_revenue: float