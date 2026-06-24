## 1. API Layer ##
# Entry point
# User request enters here
# It:
# 1. Receives input
# 2. calls planner
# 3. returns response

from fastapi import APIRouter
from core.planner import plan_trip
from memory.user_store import UserStore
from pydantic import BaseModel

router = APIRouter()
store = UserStore()


class PlanRequest(BaseModel):
    user_id: str
    text: str
    trip_id: str


@router.post("/plan")
def plan_trip_api(request: PlanRequest):

    result = plan_trip(
        user_id=request.user_id,
        text=request.text,
        trip_id="trip_puri",
        store=store
    )

    return result


class PlanResponse(BaseModel):
    preferences: dict
    group_interests: list
    itinerary: dict
