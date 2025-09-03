from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
import logging
from typing import List

from app.dependencies import get_db, get_current_user, get_current_driver, get_current_rider
from app.schemas import RideCreate, RideResponse
from app.utils.notifications import notify_rider
from app.utils.validation import validate_coordinates
from app import models

router = APIRouter(prefix="/rides", tags=["rides"])
logger = logging.getLogger(__name__)


@router.post("/", response_model=RideResponse, status_code=status.HTTP_201_CREATED)
async def create_ride(
    ride: RideCreate,
    background_tasks: BackgroundTasks,
    current_user: models.User = Depends(get_current_rider),
    db: AsyncSession = Depends(get_db)
):

    try:
        is_valid, error_msg = validate_coordinates(ride.pickup_lat, ride.pickup_lon)
        if not is_valid:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid pickup coordinates: {error_msg}"
            )

        is_valid, error_msg = validate_coordinates(ride.dropoff_lat, ride.dropoff_lon)
        if not is_valid:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid dropoff coordinates: {error_msg}"
            )

        new_ride = models.Ride(
            rider_id=current_user.id,
            pickup_lat=ride.pickup_lat,
            pickup_lon=ride.pickup_lon,
            dropoff_lat=ride.dropoff_lat,
            dropoff_lon=ride.dropoff_lon,
            price=ride.price
        )

        db.add(new_ride)
        await db.commit()
        await db.refresh(new_ride)

        logger.info(f"Ride {new_ride.id} created by rider {current_user.id}")

        return new_ride

    except HTTPException:
        await db.rollback()
        raise
    except Exception as e:
        await db.rollback()
        logger.error(f"Error creating ride: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error creating ride"
        )


@router.get("/available", response_model=List[RideResponse])
async def get_available_rides(
    current_user: models.User = Depends(get_current_driver),
    db: AsyncSession = Depends(get_db)
):

    try:
        result = await db.execute(
            select(models.Ride).where(models.Ride.status == "pending")
        )
        available_rides = result.scalars().all()

        logger.info(f"Retrieved {len(available_rides)} available rides for driver {current_user.id}")
        return available_rides

    except Exception as e:
        logger.error(f"Error retrieving available rides: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error retrieving available rides"
        )


@router.post("/{ride_id}/accept", response_model=RideResponse)
async def accept_ride(
    ride_id: int,
    background_tasks: BackgroundTasks,
    current_user: models.User = Depends(get_current_driver),
    db: AsyncSession = Depends(get_db)
):

    try:
        result = await db.execute(
            select(models.Ride).where(models.Ride.id == ride_id)
        )
        ride = result.scalar_one_or_none()

        if not ride:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Ride not found"
            )

        if ride.status != "pending":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Ride already accepted or completed"
            )

        ride.status = "accepted"
        ride.driver_id = current_user.id

        await db.commit()
        await db.refresh(ride)

        background_tasks.add_task(
            notify_rider,
            ride.id,
            current_user.id,
            ride.rider_id
        )

        logger.info(f"Ride {ride_id} accepted by driver {current_user.id}")
        return ride

    except HTTPException:
        await db.rollback()
        raise
    except Exception as e:
        await db.rollback()
        logger.error(f"Error accepting ride {ride_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error accepting ride"
        )
