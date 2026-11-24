"""Row validation: airport list loading, single-row checks, record building."""

import math
import re
from datetime import datetime


def load_airports(path: str) -> set[str]:
    airports = set()

    with open(path, "r", encoding="utf-8") as file:
        for line in file:
            code = line.strip()
            if code and not code.startswith("#"):
                airports.add(code)

    return airports


def validate_row(fields: list[str], airports: set[str]) -> str | None:
    fields = [field.strip() for field in fields]

    if len(fields) != 6:
        return "WRONG_FIELD_COUNT"

    if any(field == "" for field in fields):
        return "MISSING_FIELD"

    flight_id, origin, destination, departure, arrival, price_text = fields

    if not re.fullmatch(r"[A-Za-z0-9]{2,8}", flight_id, flags=re.ASCII):
        return "INVALID_FLIGHT_ID"

    if not re.fullmatch(r"[A-Z]{3}", origin, flags=re.ASCII) or origin not in airports:
        return "INVALID_ORIGIN"

    if (
        not re.fullmatch(r"[A-Z]{3}", destination, flags=re.ASCII)
        or destination not in airports
    ):
        return "INVALID_DESTINATION"

    if origin == destination:
        return "SAME_ORIGIN_DESTINATION"

    try:
        departure_date = datetime.strptime(departure, "%Y-%m-%d %H:%M")
        if departure_date.strftime("%Y-%m-%d %H:%M") != departure:
            return "INVALID_DEPARTURE"
    except ValueError:
        return "INVALID_DEPARTURE"

    try:
        arrival_date = datetime.strptime(arrival, "%Y-%m-%d %H:%M")
        if arrival_date.strftime("%Y-%m-%d %H:%M") != arrival:
            return "INVALID_ARRIVAL"
    except ValueError:
        return "INVALID_ARRIVAL"

    if arrival_date <= departure_date:
        return "ARRIVAL_NOT_AFTER_DEPARTURE"

    try:
        price = float(price_text)
    except ValueError:
        return "INVALID_PRICE"

    if not math.isfinite(price):
        return "INVALID_PRICE"

    if price <= 0:
        return "NON_POSITIVE_PRICE"

    return None


def to_record(fields: list[str]) -> dict:
    fields = [field.strip() for field in fields]

    return {
        "flight_id": fields[0],
        "origin": fields[1],
        "destination": fields[2],
        "departure_datetime": fields[3],
        "arrival_datetime": fields[4],
        "price": float(fields[5]),
    }
