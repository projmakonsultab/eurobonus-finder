"""Deterministic SAMPLE-DATA search engine. No live award availability is implied."""
from dataclasses import dataclass
from datetime import date, timedelta
from typing import Iterable


@dataclass(frozen=True)
class Leg:
    origin: str
    destination: str
    depart: date
    cabin: str
    points_per_person: int
    seats: int
    airline: str
    id: str


DESTINATIONS = (
    ("Tokyo", "HND", 48000, 54000, 16, "Air France"),
    ("New York", "JFK", 33000, 37000, 11, "Delta"),
    ("Seoul", "ICN", 44000, 49000, 13, "Korean Air"),
    ("Paris", "CDG", 13000, 16000, 8, "SAS"),
    ("Kapstaden", "CPT", 51000, 56000, 14, "Air France"),
    ("Rom", "FCO", 17000, 19000, 9, "SAS"),
)


def sample_legs(today: date | None = None) -> list[Leg]:
    """Synthetic, future-dated round trips for UI testing only."""
    today = today or date.today()
    result = []
    for idx, (city, code, out_price, back_price, duration, airline) in enumerate(DESTINATIONS):
        outbound = today + timedelta(days=30 + idx * 19)
        inbound = outbound + timedelta(days=duration)
        cabin = "Premium Economy" if idx in (0, 2, 4) else "Economy"
        seats = 2 if idx != 4 else 3
        result.extend((
            Leg("ARN", code, outbound, cabin, out_price, seats, airline, f"out-{idx}"),
            Leg(code, "ARN", inbound, cabin, back_price, seats, airline, f"in-{idx}"),
        ))
    return result


def estimate_points(outbound: Leg, inbound: Leg, people: int, voucher: str) -> int:
    """Demo arithmetic, NOT a SAS award chart or validated voucher quotation."""
    original = (outbound.points_per_person + inbound.points_per_person) * people
    if voucher == "Ingen voucher":
        return original
    if voucher == "Amex Premium" and outbound.cabin not in ("Economy", "Premium Economy"):
        return original
    return (original + 1) // 2


def search(
    legs: Iterable[Leg],
    *,
    people: int = 2,
    budget: int = 170000,
    min_nights: int = 7,
    max_nights: int = 21,
    max_days: int = 365,
    voucher: str = "Amex Premium",
    cabins: Iterable[str] = ("Economy", "Premium Economy"),
    destinations: Iterable[str] = (),
    today: date | None = None,
    departure_from: date | None = None,
    departure_to: date | None = None,
    airlines: Iterable[str] = (),
    min_seats: int = 1,
    sort_by: str = "Lägsta poäng",
) -> list[dict]:
    today = today or date.today()
    if not 1 <= people <= 9 or min_nights < 1 or max_nights < min_nights or max_days < 1 or budget < 0:
        raise ValueError("Ogiltiga sökparametrar")
    if min_seats < 1:
        raise ValueError("Minsta antalet platser måste vara minst 1")
    if departure_from and departure_to and departure_from > departure_to:
        raise ValueError("Startdatum måste komma före slutdatum")
    if sort_by not in ("Lägsta poäng", "Tidigaste avresa", "Flest platser"):
        raise ValueError("Okänd sortering")
    cabins = set(cabins)
    destinations = set(destinations)
    airlines = set(airlines)
    legs = list(legs)
    result = []
    seen = set()
    for out in legs:
        if out.origin != "ARN" or out.seats < max(people, min_seats) or out.cabin not in cabins:
            continue
        if not (today <= out.depart <= today + timedelta(days=max_days)):
            continue
        if departure_from and out.depart < departure_from:
            continue
        if departure_to and out.depart > departure_to:
            continue
        if airlines and out.airline not in airlines:
            continue
        if destinations and out.destination not in destinations:
            continue
        for back in legs:
            nights = (back.depart - out.depart).days
            if (back.origin != out.destination or back.destination != "ARN"
                or back.cabin != out.cabin or back.seats < max(people, min_seats)
                or not min_nights <= nights <= max_nights
                or back.depart > today + timedelta(days=max_days)):
                continue
            key = (out.id, back.id)
            if key in seen:
                continue
            seen.add(key)
            total = estimate_points(out, back, people, voucher)
            if total <= budget:
                result.append({
                    "Destination": out.destination,
                    "Utresa": out.depart.isoformat(),
                    "Hemresa": back.depart.isoformat(),
                    "Nätter": nights,
                    "Kabin": out.cabin,
                    "Flygbolag": out.airline,
                    "Platser": min(out.seats, back.seats),
                    "Poäng (demoestimat)": total,
                    "Datakälla": "SIMULERADE TESTDATA",
                })
    sort_keys = {
        "Lägsta poäng": lambda x: (x["Poäng (demoestimat)"], x["Utresa"]),
        "Tidigaste avresa": lambda x: (x["Utresa"], x["Poäng (demoestimat)"]),
        "Flest platser": lambda x: (-x["Platser"], x["Poäng (demoestimat)"]),
    }
    return sorted(result, key=sort_keys[sort_by])


def names_for_codes():
    return {code: name for name, code, *_ in DESTINATIONS}
