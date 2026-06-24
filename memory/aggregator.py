## 4b. Memory Layer part 2 ##
# combines preferences

from collections import Counter


def aggregate_preferences(trip_data):
    interests = []

    users = trip_data.get("users", {})

    for user in users:
        interests.extend(users[user]["interests"])

    counts = Counter(interests)

    sorted_interests = [i for i, _ in counts.most_common()]

    return sorted_interests
