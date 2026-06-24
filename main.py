# from voice.tts import speak
# from voice.recorder import record_audio
# from voice.stt import transcribe
# from llm.preference_extractor import extract_preferences
# from memory.user_store import UserStore
# from memory.aggregator import aggregate_preferences
# from llm.itinerary_generator import generate_itinerary
# from core.planner import plan_trip
# import json

from fastapi import FastAPI
from api.routes import router

app = FastAPI()
app.include_router(router)

# store = UserStore()

# trip_id = "trip_puri"

# while True:
#     user_id = input("\nEnter user name (or 'done'): ").lower()

#     if user_id == "done":
#         break

#     audio_file = record_audio()
#     print("Recorded file:", audio_file)

#     text = transcribe(audio_file)
#     print("\n Final text: ", text)

#     result = plan_trip(
#         user_id=user_id,
#         text=text,
#         trip_id=trip_id,
#         store=store
#     )
#     print("\nExtracted:", result["preferences"])
#     print("\nGroup Interests:", result["group_interests"])

# itinerary = result["itinerary"]
# print("\nGenerated Itinerary:\n")
# print(itinerary)


# speak(json.dumps(itinerary))
