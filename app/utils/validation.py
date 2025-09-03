"""Validation utilities."""
from typing import Tuple
import logging

logger = logging.getLogger(__name__)


def validate_coordinates(lat: float, lon: float) -> Tuple[bool, str]:
    """
    Validate latitude and longitude coordinates.

    Args:
        lat: Latitude value
        lon: Longitude value

    Returns:
        Tuple of (is_valid, error_message)
    """
    try:
        if not (-90 <= lat <= 90):
            return False, "Latitude must be between -90 and 90"

        if not (-180 <= lon <= 180):
            return False, "Longitude must be between -180 and 180"

        return True, ""
    except Exception as e:
        logger.error(f"Error validating coordinates: {e}")
        return False, f"Error validating coordinates: {e}"