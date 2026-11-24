"""Flight database query functions."""

from datetime import datetime

ALLOWED_KEYS = {
    "flight_id",
    "origin",
    "destination",
    "departure_datetime",
    "arrival_datetime",
    "price",
    "min_price",
    "sort_by",
    "order",
    "limit",
}

SORT_KEYS = {
    "flight_id",
    "origin",
    "destination",
    "departure_datetime",
    "arrival_datetime",
    "price",
}


def valid_datetime(value):
    if not isinstance(value, str):
        return False

    try:
        parsed = datetime.strptime(value, "%Y-%m-%d %H:%M")
        return parsed.strftime("%Y-%m-%d %H:%M") == value
    except ValueError:
        return False


def run_query(db: list[dict], query: dict) -> dict:
    return run_queries(db, [query])[0]


def run_queries(db: list[dict], queries: dict | list) -> list[dict]:
    if isinstance(queries, dict):
        queries = [queries]

    results = []

    for query in queries:
        if not isinstance(query, dict):
            results.append(
                {
                    "query": query,
                    "error": "INVALID_QUERY",
                    "matches": [],
                }
            )
            continue

        valid = True

        if any(key not in ALLOWED_KEYS for key in query):
            valid = False

        for key in ("flight_id", "origin", "destination"):
            if key in query and not isinstance(query[key], str):
                valid = False

        for key in ("departure_datetime", "arrival_datetime"):
            if key in query and not valid_datetime(query[key]):
                valid = False

        for key in ("price", "min_price"):
            if key in query:
                value = query[key]
                if isinstance(value, bool) or not isinstance(value, (int, float)):
                    valid = False

        if "sort_by" in query and query["sort_by"] not in SORT_KEYS:
            valid = False

        if "order" in query:
            if query["order"] not in ("asc", "desc") or "sort_by" not in query:
                valid = False

        if "limit" in query:
            limit = query["limit"]
            if isinstance(limit, bool) or not isinstance(limit, int) or limit < 0:
                valid = False

        if not valid:
            results.append(
                {
                    "query": query,
                    "error": "INVALID_QUERY",
                    "matches": [],
                }
            )
            continue

        matches = []

        for flight in db:
            if "flight_id" in query and flight["flight_id"] != query["flight_id"]:
                continue

            if "origin" in query and flight["origin"] != query["origin"]:
                continue

            if "destination" in query and flight["destination"] != query["destination"]:
                continue

            if (
                "departure_datetime" in query
                and flight["departure_datetime"] < query["departure_datetime"]
            ):
                continue

            if (
                "arrival_datetime" in query
                and flight["arrival_datetime"] > query["arrival_datetime"]
            ):
                continue

            if "price" in query and flight["price"] > query["price"]:
                continue

            if "min_price" in query and flight["price"] < query["min_price"]:
                continue

            matches.append(flight)

        if "sort_by" in query:
            matches.sort(
                key=lambda flight: flight[query["sort_by"]],
                reverse=query.get("order", "asc") == "desc",
            )

        if "limit" in query:
            matches = matches[: query["limit"]]

        results.append(
            {
                "query": query,
                "matches": matches,
            }
        )

    return results
