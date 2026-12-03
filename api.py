
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from agents.travel_agent import run_trip_agent

app = FastAPI(title="TripPilot API")


class TripRequest(BaseModel):
    origin: str
    destination: str
    start_date: str
    end_date: str
    budget: float
    travellers: int
    preferences: str = ""


@app.get("/")
def home():
    return {"message": "TripPilot API is running!"}


@app.post("/plan-trip")
def plan_trip(trip: TripRequest):
    if not trip.origin.strip() or not trip.destination.strip():
        raise HTTPException(status_code=400, detail="Origin and destination are required.")

    if trip.start_date >= trip.end_date:
        raise HTTPException(status_code=400, detail="Return date must be after departure date.")

    if trip.budget <= 0 or trip.travellers < 1:
        raise HTTPException(status_code=400, detail="Invalid budget or traveller count.")

    trip_details = {
        **trip.model_dump(),
        "research": {},
        "estimated_daily_cost": 0.0,
        "over_budget": False,
        "weather_risk": False,
        "itinerary": "",
        "messages": []
    }

    try:
        return run_trip_agent(trip_details)
    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error))
