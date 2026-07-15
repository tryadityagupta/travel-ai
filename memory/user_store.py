"""In-memory persistence for one guided trip-planning session."""

from __future__ import annotations

from copy import deepcopy
from typing import Any


class TripAlreadyExistsError(ValueError):
    """Raised when a caller tries to create an existing trip id."""


class TripNotFoundError(KeyError):
    """Raised when a caller references a trip that has not been created."""


class UserStore:
    """Store trip setup data and participant preferences in process memory.

    The canonical shape is ``trip_id -> trip_details + users -> user -> interests``.
    Keeping this behind a small interface makes replacing it with Redis later a
    storage change rather than an API or LLM change.
    """

    def __init__(self) -> None:
        self.trips: dict[str, dict[str, Any]] = {}

    def create_trip(
        self,
        trip_id: str,
        *,
        destination: str,
        budget: str,
        duration_value: int,
        duration_unit: str,
    ) -> None:
        if trip_id in self.trips:
            raise TripAlreadyExistsError(f"Trip '{trip_id}' already exists.")

        self.trips[trip_id] = {
            "trip_details": {
                "destination": destination,
                "budget": budget,
                "duration_value": duration_value,
                "duration_unit": duration_unit,
            },
            "users": {},
        }

    def add_preference(
        self,
        trip_id: str,
        user_id: str,
        display_name: str,
        interests: list[str],
    ) -> None:
        trip = self._get_trip_reference(trip_id)
        users = trip["users"]

        if user_id not in users:
            users[user_id] = {
                "display_name": display_name,
                "interests": [],
            }

        existing = users[user_id]["interests"]
        # dict.fromkeys removes duplicates while preserving the order people spoke.
        users[user_id]["interests"] = list(dict.fromkeys(existing + interests))

    def get_trip(self, trip_id: str) -> dict[str, Any]:
        """Return a copy so callers cannot mutate session state accidentally."""

        return deepcopy(self._get_trip_reference(trip_id))

    def _get_trip_reference(self, trip_id: str) -> dict[str, Any]:
        try:
            return self.trips[trip_id]
        except KeyError as error:
            raise TripNotFoundError(f"Trip '{trip_id}' was not found.") from error
