"""HTTP boundary for a guided multi-user trip-planning session."""

from __future__ import annotations

import logging
from typing import Literal

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field

from core.planner import capture_preference, plan_trip
from core.trip_input import normalise_user_id
from memory.user_store import TripAlreadyExistsError, TripNotFoundError, UserStore


logger = logging.getLogger(__name__)
router = APIRouter(tags=["trip planning"])
store = UserStore()

DurationUnit = Literal["hours", "days", "nights"]


class TripSetupRequest(BaseModel):
    trip_id: str = Field(min_length=1, max_length=100)
    destination: str = Field(min_length=1, max_length=100)
    budget: str = Field(min_length=1, max_length=100)
    duration_value: int = Field(gt=0, le=8760)
    duration_unit: DurationUnit


class TripDetailsResponse(BaseModel):
    destination: str
    budget: str
    duration_value: int
    duration_unit: DurationUnit


class TripSetupResponse(BaseModel):
    trip_id: str
    trip_details: TripDetailsResponse


class PreferenceCaptureRequest(BaseModel):
    speaker_name: str = Field(min_length=1, max_length=80)
    statement: str = Field(min_length=1, max_length=1000)


class PreferenceCaptureResponse(BaseModel):
    trip_id: str
    user_id: str
    speaker_name: str
    interests: list[str]


class ParticipantResponse(BaseModel):
    speaker_name: str
    interests: list[str]


class TripPlanResponse(BaseModel):
    trip_id: str
    trip_details: TripDetailsResponse
    participants: list[ParticipantResponse]
    group_interests: list[str]
    itinerary: dict[str, list[str]]


@router.post(
    "/trips",
    response_model=TripSetupResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_trip(request: TripSetupRequest) -> dict:
    """Persist the destination, group budget, and duration before anyone speaks."""

    try:
        store.create_trip(
            request.trip_id,
            destination=request.destination.strip(),
            budget=request.budget.strip(),
            duration_value=request.duration_value,
            duration_unit=request.duration_unit,
        )
    except TripAlreadyExistsError as error:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(error)) from error

    logger.info("Created trip '%s'.", request.trip_id)
    return {
        "trip_id": request.trip_id,
        "trip_details": {
            "destination": request.destination.strip(),
            "budget": request.budget.strip(),
            "duration_value": request.duration_value,
            "duration_unit": request.duration_unit,
        },
    }


@router.post(
    "/trips/{trip_id}/preferences",
    response_model=PreferenceCaptureResponse,
)
def add_trip_preference(
    trip_id: str,
    request: PreferenceCaptureRequest,
) -> dict:
    """Record one self-identified speaker's normalized preferences."""

    user_id = normalise_user_id(request.speaker_name)
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="The speaker name must contain letters or numbers.",
        )

    try:
        preferences = capture_preference(
            trip_id=trip_id,
            user_id=user_id,
            speaker_name=request.speaker_name.strip(),
            statement=request.statement.strip(),
            store=store,
        )
    except TripNotFoundError as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error)) from error

    return {
        "trip_id": trip_id,
        "user_id": user_id,
        "speaker_name": request.speaker_name.strip(),
        "interests": preferences["interests"],
    }


@router.post("/trips/{trip_id}/itinerary", response_model=TripPlanResponse)
def generate_trip_itinerary(trip_id: str) -> dict:
    """Create the itinerary only after the client ends preference collection."""

    try:
        return plan_trip(trip_id=trip_id, store=store)
    except TripNotFoundError as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error)) from error
