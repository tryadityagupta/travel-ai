"""Voice-first guided client for a multi-user Travel AI planning session.

Run the FastAPI server first, then run this file in a second terminal. In the
default voice mode, every prompt is spoken and the microphone starts recording
automatically when the prompt finishes. A text-only development mode is also
available through ``TRAVEL_AI_INPUT_MODE=text``.
"""

from __future__ import annotations

import logging
import re
from uuid import uuid4

import requests

from config import settings
from core.trip_input import clean_budget, clean_destination, clean_speaker_name, parse_duration
from voice.recorder import record_audio
from voice.stt import transcribe
from voice.tts import speak


logger = logging.getLogger(__name__)
API_BASE_URL = settings.api_base_url.rstrip("/")


def ask(question: str) -> str:
    """Speak a question, then record a voice answer or use explicit text mode."""

    while True:
        print(f"\nAssistant: {question}")
        speak(question)

        if settings.input_mode == "text":
            typed_answer = input("Type your answer: ").strip()
            if typed_answer:
                return typed_answer
            print("Please type an answer.")
            continue

        if settings.input_mode != "voice":
            raise RuntimeError(
                "TRAVEL_AI_INPUT_MODE must be either 'voice' or 'text'."
            )

        try:
            answer = transcribe(record_audio())
        except Exception as error:  # Hardware and network failures are recoverable here.
            logger.exception(
                "Could not capture or transcribe speech: %s", error)
            print("I could not hear you. Please try again or type your answer.")
            continue

        if answer.strip():
            print(f"You said: {answer}")
            return answer.strip()

        print("I did not catch that. Please try again.")


def ask_for_duration() -> tuple[int, str]:
    """Collect a duration that the backend can use as structured trip metadata."""

    while True:
        answer = ask(
            "How long is the trip? Please say a number and unit, for example, "
            "three days, two nights, or forty eight hours."
        )
        duration = parse_duration(answer)
        if duration is not None:
            return duration

        speak("I need a number and a unit such as three days, two nights, or forty eight hours.")


def post_json(path: str, payload: dict | None = None) -> dict:
    """Call the backend and turn HTTP errors into a readable CLI failure."""

    response = requests.post(
        f"{API_BASE_URL}{path}", json=payload, timeout=120)
    try:
        response.raise_for_status()
    except requests.HTTPError as error:
        detail = response.text[:500]
        raise RuntimeError(f"Backend request failed: {detail}") from error
    return response.json()


def ask_if_another_person_wants_to_speak() -> bool:
    """Return only after the voice answer clearly indicates yes or no."""

    while True:
        answer = ask(
            "Would another person like to share their preferences? Please say yes or no.")
        words = set(re.findall(r"[a-z]+", answer.lower()))
        if words & {"yes", "yeah", "yep", "sure"}:
            return True
        if words & {"no", "nope", "nah", "done"}:
            return False

        speak(
            "Please answer yes if another person wants to speak, or no if everyone is done.")


def format_itinerary(plan: dict) -> str:
    """Convert the structured API result into natural text for terminal and TTS."""

    details = plan["trip_details"]
    introduction = (
        f"Here is your {details['duration_value']} {details['duration_unit']} itinerary "
        f"for {details['destination']} within the group budget of {details['budget']}."
    )
    periods = []
    for period, activities in plan["itinerary"].items():
        label = period.replace("_", " ")
        periods.append(f"{label}: {', '.join(activities)}.")

    return " ".join([introduction, *periods])


def run_voice_session() -> None:
    """Run one complete trip conversation in the required collection order."""

    if settings.input_mode == "voice":
        print("Voice mode is active. The microphone will record after each spoken prompt.")
    elif settings.input_mode == "text":
        print("Text mode is active. Set TRAVEL_AI_INPUT_MODE=voice for microphone input.")

    speak("Welcome to Travel AI. I will collect the group trip details, then each person's preferences.")
    destination = clean_destination(
        ask("First, where would your group like to go?"))
    budget = clean_budget(
        ask("What is the total group budget? Please include the currency if you can."))
    duration_value, duration_unit = ask_for_duration()

    trip_id = f"trip_{uuid4().hex[:8]}"
    post_json(
        "/trips",
        {
            "trip_id": trip_id,
            "destination": destination,
            "budget": budget,
            "duration_value": duration_value,
            "duration_unit": duration_unit,
        },
    )
    print(f"\nTrip session created: {trip_id}")

    while True:
        print("\nAssistant: Who is speaking?")
        speak("Who is speaking? Please type your name.")

        speaker_name = input("Name: ").strip()

        if not speaker_name:
            print("Please enter a valid name.")
            continue

        while True:
            statement = ask(
                f"Thanks, {speaker_name}. What would you most like to do on this trip?"
            )
            preference_result = post_json(
                f"/trips/{trip_id}/preferences",
                {"speaker_name": speaker_name, "statement": statement},
            )
            interests = preference_result["interests"]
            if interests:
                heard = ", ".join(interests)
                speak(
                    f"I recorded these interests for {speaker_name}: {heard}.")
                break

            speak("I could not identify a travel preference. Please tell me an activity or interest you would enjoy.")

        if not ask_if_another_person_wants_to_speak():
            break

    speak("Everyone has spoken. I am now creating a balanced group itinerary.")
    plan = post_json(f"/trips/{trip_id}/itinerary")
    itinerary_text = format_itinerary(plan)
    print(
        f"\nGroup interests, frequency-ranked: {', '.join(plan['group_interests'])}")
    print(f"\nItinerary:\n{itinerary_text}")
    print("\nAssistant: I have created your itinerary. I will now read it aloud.")
    speak(itinerary_text)


if __name__ == "__main__":
    try:
        run_voice_session()
    except KeyboardInterrupt:
        print("\nTravel AI session ended.")
    except (requests.RequestException, RuntimeError) as error:
        logger.error("Travel AI session ended because of an error: %s", error)
        print(f"\nTravel AI could not complete the session: {error}")
