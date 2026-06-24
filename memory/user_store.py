## 4a. Memory Layer Part 1 ##
# Stores user data
class UserStore:
    def __init__(self):
        self.trips = {}

    def add_preference(self, trip_id, user_id, interests):

        if trip_id not in self.trips:
            self.trips[trip_id] = {"users": {}}

        if user_id not in self.trips[trip_id]["users"]:
            self.trips[trip_id]["users"][user_id] = {"interests": []}

        existing = self.trips[trip_id]["users"][user_id]["interests"]

        self.trips[trip_id]["users"][user_id]["interests"] = list(
            set(existing + interests))

    def get_trip(self, trip_id):
        return self.trips.get(trip_id, {})
