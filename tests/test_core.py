"""Offline tests for deterministic conversation and memory behavior."""

import unittest

from core.trip_input import (
    clean_budget,
    clean_destination,
    clean_speaker_name,
    normalise_user_id,
    parse_duration,
)
from memory.aggregator import aggregate_preferences
from memory.user_store import UserStore


class TripInputTests(unittest.TestCase):
    def test_parses_numeric_and_spoken_duration(self) -> None:
        self.assertEqual(parse_duration("we have 48 hours"), (48, "hours"))
        self.assertEqual(parse_duration("three nights"), (3, "nights"))
        self.assertEqual(parse_duration("forty eight hours"), (48, "hours"))
        self.assertIsNone(parse_duration("a long weekend"))

    def test_normalises_spoken_name_to_user_id(self) -> None:
        self.assertEqual(normalise_user_id("Aditi Sharma"), "aditi_sharma")

    def test_cleans_spoken_trip_answers(self) -> None:
        self.assertEqual(clean_destination("I want to go to Goa."), "Goa")
        self.assertEqual(
            clean_budget("The total group budget is ten thousand rupees."),
            "ten thousand rupees",
        )
        self.assertEqual(clean_speaker_name("Olympia is speaking."), "Olympia")


class UserStoreTests(unittest.TestCase):
    def test_preserves_trip_details_and_deduplicates_one_person(self) -> None:
        store = UserStore()
        store.create_trip(
            "puri_2026",
            destination="Puri",
            budget="50,000 INR",
            duration_value=3,
            duration_unit="days",
        )
        store.add_preference("puri_2026", "aditi", "Aditi", ["culture", "food"])
        store.add_preference("puri_2026", "aditi", "Aditi", ["food", "beach"])

        trip = store.get_trip("puri_2026")
        self.assertEqual(trip["trip_details"]["destination"], "Puri")
        self.assertEqual(
            trip["users"]["aditi"]["interests"], ["culture", "food", "beach"]
        )

    def test_frequency_rank_counts_each_participant_once_per_interest(self) -> None:
        store = UserStore()
        store.create_trip(
            "puri_2026",
            destination="Puri",
            budget="50,000 INR",
            duration_value=3,
            duration_unit="days",
        )
        store.add_preference("puri_2026", "aditi", "Aditi", ["culture", "beach"])
        store.add_preference("puri_2026", "rohan", "Rohan", ["beach", "food"])

        self.assertEqual(aggregate_preferences(store.get_trip("puri_2026")), ["beach", "culture", "food"])


if __name__ == "__main__":
    unittest.main()
