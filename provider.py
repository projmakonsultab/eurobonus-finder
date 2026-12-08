"""Optional read-only Seats.aero EuroBonus cached availability adapter.

This does not verify bookability with SAS, voucher discounts, or partner eligibility.
No requests are made without an explicitly configured private API key.
"""
import json
import re
from dataclasses import dataclass
from datetime import date
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

API_URL = "https://seats.aero/partnerapi/search"
IATA = re.compile(r"^[A-Z]{3}$")
CABINS = {"Y": "Economy", "J": "Business"}


class ProviderError(Exception):
    """A safe, non-secret error to display to the user."""


@dataclass(frozen=True)
class CachedAward:
    origin: str
    destination: str
    departure: str
    cabin: str
    seats: int
    points_per_person: int
    airlines: str
    updated_at: str

    def as_row(self):
        return {
            "Från": self.origin,
            "Till": self.destination,
            "Avresa": self.departure,
            "Kabin": self.cabin,
            "Platser": self.seats,
            "Leverantörens poäng/person": self.points_per_person,
            "Flygbolag": self.airlines,
            "Senast uppdaterad": self.updated_at,
            "Källa": "Seats.aero – cache",
        }


def normalize_summary(payload, *, origin, destination, people=2):
    """Convert only documented, explicit EuroBonus Y/J cache summary records.

    Ignore incomplete, unknown-source, or price-less records rather than guessing.
    """
    if not isinstance(payload, dict) or not isinstance(payload.get("data"), list):
        raise ProviderError("API:t gav ett oväntat svarsformat; inga resor kan visas.")
    results = []
    for item in payload["data"]:
        if not isinstance(item, dict):
            continue
        route = item.get("Route") or {}
        if not isinstance(route, dict):
            continue
        if str(item.get("Source", route.get("Source", ""))).lower() != "eurobonus":
            continue
        if route.get("OriginAirport") != origin or route.get("DestinationAirport") != destination:
            continue
        day = str(item.get("Date", ""))[:10]
        try:
            date.fromisoformat(day)
        except ValueError:
            continue
        for code, cabin in CABINS.items():
            if item.get(code + "Available") is not True:
                continue
            try:
                seats = int(item.get(code + "RemainingSeats", 0))
                points = int(item.get(code + "MileageCost", 0))
            except (TypeError, ValueError):
                continue
            if seats < people or points <= 0:
                continue
            results.append(CachedAward(
                origin=origin, destination=destination, departure=day,
                cabin=cabin, seats=seats, points_per_person=points,
                airlines=str(item.get(code + "Airlines") or ""),
                updated_at=str(item.get("UpdatedAt") or ""),
            ))
    return sorted(results, key=lambda a: (a.departure, a.points_per_person, a.cabin))


def fetch_cached_awards(
    api_key: str, origin: str, destination: str, start: date, end: date,
    people: int = 2, *, opener=urlopen,
):
    """One read-only GET search, intentionally capped to avoid hidden rate costs."""
    if not api_key or not api_key.strip():
        raise ProviderError("Seats.aero-nyckel saknas i serverns hemliga inställningar.")
    if not IATA.fullmatch(origin) or not IATA.fullmatch(destination) or origin == destination:
        raise ProviderError("Ogiltig flygplatskod.")
    if start > end or (end - start).days > 365 or people not in (1, 2):
        raise ProviderError("Ogiltigt datumintervall eller antal resenärer.")
    params = urlencode({
        "origin_airport": origin,
        "destination_airport": destination,
        "start_date": start.isoformat(),
        "end_date": end.isoformat(),
        "sources": "eurobonus",
        "take": 1000,
    })
    request = Request(
        API_URL + "?" + params,
        headers={
            "Partner-Authorization": api_key,
            "Accept": "application/json",
            "User-Agent": "EuroBonusFinder/0.1 personal read-only prototype",
        },
        method="GET",
    )
    try:
        with opener(request, timeout=25) as response:
            payload = json.load(response)
    except HTTPError as exc:
        if exc.code in (401, 403):
            raise ProviderError("API-åtkomst nekades. Kontrollera abonnemang och nyckel.") from None
        if exc.code == 429:
            raise ProviderError("API:ets anropsgräns har nåtts. Försök senare.") from None
        raise ProviderError(f"Datakällan svarade med HTTP {exc.code}.") from None
    except (URLError, TimeoutError, OSError):
        raise ProviderError("Det gick inte att nå datakällan.") from None
    except (ValueError, UnicodeError):
        raise ProviderError("Datakällan skickade ett ogiltigt JSON-svar.") from None
    parsed = normalize_summary(payload, origin=origin, destination=destination, people=people)
    # The API is paginated. Do not silently interpret an incomplete page as exhaustive.
    truncated = len(payload["data"]) >= 1000 or bool(payload.get("hasMore") or payload.get("HasMore"))
    return parsed, truncated
