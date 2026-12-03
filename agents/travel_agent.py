
import os
from typing import TypedDict

from dotenv import load_dotenv
from langgraph.graph import StateGraph, START, END
from langchain_groq import ChatGroq

from tools.travel_tools import search_travel_options, search_stays
from services.weather import get_weather_for_destination 
load_dotenv()


class TravelState(TypedDict):
    origin: str
    destination: str
    start_date: str
    end_date: str
    budget: float
    travellers: int
    preferences: str
    research: dict
    estimated_daily_cost: float
    over_budget: bool
    weather_risk: bool
    itinerary: str
    messages: list


def research_node(state: TravelState):
    transport = search_travel_options(
        state["origin"],
        state["destination"],
        state["start_date"]
    )

    stays = search_stays(
        state["destination"],
        state["start_date"],
        state["end_date"]
    )
        

    weather = get_weather_for_destination(
        state["destination"],
        state["start_date"],
        state["end_date"]
    ) 

    return {
        "research": {
            "transport": transport,
            "stays": stays,
            "weather": weather
        },
        "messages": [
            "Transport, accommodation and weather research completed."
        ]
    }


def evaluate_budget_node(state: TravelState):
    from datetime import date

    start = date.fromisoformat(state["start_date"])
    end = date.fromisoformat(state["end_date"])
    days = max((end - start).days, 1)

    # Basic planning allowance, not the actual trip cost.
    daily_allowance = 1500 * state["travellers"]
    estimated_total = daily_allowance * days

    return {
        "estimated_daily_cost": estimated_total,
        "over_budget": estimated_total > state["budget"],
        "messages": [
            f"Estimated basic allowance for {days} days: ₹{estimated_total}"
        ]
    }

def evaluate_weather_node(state: TravelState):
    weather_data = state["research"].get("weather")

    if not weather_data or not weather_data.get("success"):
        return {
            "messages": ["Weather unavailable. Using the normal itinerary."]
        }

    daily = weather_data.get("weather", {})
    rain = daily.get("precipitation_probability_max", [])

    rainy_days = sum(
        1 for probability in rain
        if probability is not None and probability >= 60
    )

    return {
        "weather_risk": rainy_days > 0, 
        "messages": [
            f"Weather evaluation completed. Rainy days detected: {rainy_days}."
        ]
    }

def choose_next_step(state: TravelState):
    if state["over_budget"]:
        return "budget_replan"

    if state.get("weather_risk", False):
        return "weather_replan"

    return "generate_itinerary"  


def budget_replan_node(state: TravelState):
    return {
        "messages": [
            "Budget check detected a possible budget mismatch. "
            "The itinerary will prioritise affordable activities and stays."
        ]
    }

def weather_replan_node(state: TravelState):
    return {
        "messages": [
            "Rain risk detected. The itinerary will prioritise indoor activities "
            "and include alternative plans for rainy days."
        ]
    } 


def generate_itinerary_node(state: TravelState):
    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        return {
            "itinerary": "GROQ_API_KEY is missing. Please configure it in your .env file."
        }

    try:
        llm = ChatGroq(
            model="openai/gpt-oss-20b",
            temperature=0.2,
            api_key=api_key
        ) 

        prompt = f"""
You are TripPilot, an AI travel planning assistant.

Create a practical day-wise travel itinerary.

TRIP DETAILS:
Starting location: {state['origin']}
Destination: {state['destination']}
Start date: {state['start_date']}
End date: {state['end_date']}
Budget: ₹{state['budget']}
Travellers: {state['travellers']}
Preferences: {state['preferences']}

RESEARCH RESULTS:
{state['research']}
WEATHER INFORMATION:
{state['research'].get('weather')}

WEATHER INSTRUCTIONS:
1. Check the weather forecast for each available day.
2. If rain is expected, suggest indoor activities as alternatives.
3. If weather data is unavailable, clearly mention that.
4. Never invent weather forecasts.

BUDGET CHECK:
Estimated basic allowance: ₹{state['estimated_daily_cost']}
Over budget: {state['over_budget']}

INSTRUCTIONS:
1. Create a day-wise itinerary.
2. Suggest activities and food options.
3. Consider the user's preferences.
4. If over budget, suggest cheaper alternatives.
5. Never invent confirmed ticket prices or hotel availability.
6. Clearly label unverified prices as estimates.
7. Mention when transport or stay search is unavailable.
8. Do not book or pay for anything.
"""

        response = llm.invoke(prompt)

        return {"itinerary": response.content}

    except Exception as error:
        return {
            "itinerary": f"AI itinerary generation failed: {error}"
        }



def build_travel_graph():
    graph = StateGraph(TravelState)

    graph.add_node("research", research_node)
    graph.add_node("evaluate_budget", evaluate_budget_node)
    graph.add_node("evaluate_weather", evaluate_weather_node)
    graph.add_node("budget_replan", budget_replan_node)
    graph.add_node("weather_replan", weather_replan_node)
    graph.add_node("generate_itinerary", generate_itinerary_node)

    graph.add_edge(START, "research")
    graph.add_edge("research", "evaluate_budget")
    graph.add_edge("evaluate_budget", "evaluate_weather")

    graph.add_conditional_edges(
        "evaluate_weather",
        choose_next_step,
        {
            "budget_replan": "budget_replan",
            "weather_replan": "weather_replan",
            "generate_itinerary": "generate_itinerary"
        }
    )

    graph.add_edge("budget_replan", "generate_itinerary")
    graph.add_edge("weather_replan", "generate_itinerary")
    graph.add_edge("generate_itinerary", END)

    return graph.compile()

travel_graph = build_travel_graph()

def run_trip_agent(trip_details):
    return travel_graph.invoke(trip_details) 
