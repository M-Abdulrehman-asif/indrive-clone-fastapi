import logging

logger = logging.getLogger(__name__)


async def notify_rider(ride_id: int, driver_id: int, rider_id: int):
    """
    Simulate notifying a rider that their ride has been accepted.

    Args:
        ride_id: ID of the ride
        driver_id: ID of the driver who accepted the ride
        rider_id: ID of the rider to notify
    """
    try:
        logger.info(f"Notifying rider {rider_id} that driver {driver_id} accepted ride {ride_id}")
        print(f"RIDE ACCEPTED: Ride {ride_id} was accepted by driver {driver_id}. "
              f"Rider {rider_id} has been notified.")

        import asyncio
        await asyncio.sleep(0.1)

    except Exception as e:
        logger.error(f"Failed to notify rider {rider_id} for ride {ride_id}: {e}")
