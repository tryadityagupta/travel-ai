## 2. Core Layer ##
# Brain coordinator
# It connects everything together
# text -> preference -> memory -> itinerary

from llm.preference_extractor import extract_preferences
from memory.aggregator import aggregate_preferences
from llm.itinerary_generator import generate_itinerary


def plan_trip(user_id, text, trip_id, store):
    # Step 1: Extract preferences
    prefs = extract_preferences(text)

    interests = prefs.get("interests", [])

    # Step 2: Update memory (append, not overwrite)
    if interests:
        existing = store.trips.get(trip_id, {}).get(
            "users", {}).get(user_id, {}).get("interests", [])
        updated = list(set(existing + interests))

        store.add_preference(trip_id, user_id, updated)

    # Step 3: Aggregate group preferences
    trip_data = store.get_trip(trip_id)
    group_interests = aggregate_preferences(trip_data)

    # Step 4: Generate itinerary
    itinerary = generate_itinerary(
        destination=prefs.get("destination", "Puri"),
        days=prefs.get("days", 3),
        interests=group_interests
    )

    return {
        "preferences": prefs,
        "group_interests": group_interests,
        "itinerary": itinerary
    }
