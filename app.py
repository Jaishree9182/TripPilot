
import streamlit as st
from datetime import date, timedelta

from agents.travel_agent import run_trip_agent

st.set_page_config(
    page_title="TripPilot",
    page_icon="✈️",
    layout="wide"
)

st.title("✈️ TripPilot")
st.subheader("Your AI-powered autonomous travel planner")
st.write(
    "Plan your journey, compare travel research, "
    "estimate your budget and generate a personalised itinerary."
)

with st.form("trip_form"):
    col1, col2 = st.columns(2)

    with col1:
        origin = st.text_input("Starting location", placeholder="Bengaluru")
        destination = st.text_input("Destination", placeholder="Goa")
        start_date = st.date_input("Departure date", value=date.today() + timedelta(days=7))

    with col2:
        end_date = st.date_input("Return date", value=date.today() + timedelta(days=10))
        budget = st.number_input("Total budget (₹)", min_value=1000, value=15000, step=1000)
        travellers = st.number_input("Number of travellers", min_value=1, max_value=20, value=2)

    preferences = st.text_area(
        "Travel preferences",
        placeholder="Beaches, nature, adventure, budget-friendly hotels..."
    )

    submitted = st.form_submit_button("🚀 Plan My Trip")

if submitted:
    if not origin.strip() or not destination.strip():
        st.error("Please enter both starting location and destination.")

    elif start_date >= end_date:
        st.error("Return date must be after departure date.")

    else:
        trip_details = {
            "origin": origin.strip(),
            "destination": destination.strip(),
            "start_date": start_date.isoformat(),
            "end_date": end_date.isoformat(),
            "budget": float(budget),
            "travellers": int(travellers),
            "preferences": preferences.strip(),
            "research": {},
            "estimated_daily_cost": 0.0,
            "over_budget": False,
            "weather_risk": False,
            "itinerary": "",
            "messages": []
        }

        with st.spinner("TripPilot is researching and planning your trip..."):
            try:
                result = run_trip_agent(trip_details)

                st.success("Your trip plan is ready!")

                st.header("📍 Your Travel Plan")
                st.markdown(result["itinerary"])

                st.header("💰 Budget Evaluation")

                st.metric(
                    "Estimated basic planning allowance (entire trip)",
                    f"₹{result['estimated_daily_cost']:,.0f}"
                )

                st.caption(
                    "This is a rough allowance of ₹1,500 per traveller per day. "
                    "It is NOT the complete trip cost or a live price estimate."
                )

                if result["over_budget"]:
                    st.warning("The basic planning allowance exceeds your budget.")
                else:
                    st.info("The basic planning allowance is within your budget.")

                st.header("🔍 Research Results") 

                research = result["research"]

                st.subheader("Transport")
                st.write(research["transport"]["message"])

                for item in research["transport"]["results"]:
                    st.markdown(f"**{item.get('title', 'Search result')}**")
                    st.write(item.get("content", ""))
                    if item.get("url"):
                        st.markdown(f"[View source]({item['url']})")

                st.subheader("Accommodation")
                st.write(research["stays"]["message"])

                for item in research["stays"]["results"]:
                    st.markdown(f"**{item.get('title', 'Search result')}**")
                    st.write(item.get("content", ""))
                    if item.get("url"):
                        st.markdown(f"[View source]({item['url']})")

                st.caption(
                    "Prices and availability are not confirmed. "
                    "Verify directly with travel providers. TripPilot does not make bookings or payments."
                )

            except Exception as error:
                st.error(f"Something went wrong: {error}")
