"""Offline contract tests for optional read-only live provider."""
import io
import json
import unittest
from datetime import date
from urllib.error import HTTPError
from provider import fetch_cached_awards, normalize_summary, ProviderError


def sample_payload():
    return {"data": [{
        "Source": "eurobonus",
        "Route": {"OriginAirport": "ARN", "DestinationAirport": "JFK", "Source": "eurobonus"},
        "Date": "2027-03-10",
        "YAvailable": True, "YMileageCost": "30000", "YRemainingSeats": 2,
        "YAirlines": "SK", "UpdatedAt": "2026-12-08T08:00:00Z",
        "JAvailable": True, "JMileageCost": "60000", "JRemainingSeats": 1,
    }]}


class MockResponse(io.BytesIO):
    def __enter__(self):
        return self
    def __exit__(self, *args):
        self.close()


class ProviderTests(unittest.TestCase):
    def test_summary_requires_enough_seats(self):
        rows = normalize_summary(sample_payload(), origin="ARN", destination="JFK", people=2)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0].cabin, "Economy")
        self.assertEqual(rows[0].points_per_person, 30000)

    def test_bad_program_filtered(self):
        payload = sample_payload()
        payload["data"][0]["Source"] = "delta"
        self.assertEqual(normalize_summary(payload, origin="ARN", destination="JFK"), [])

    def test_wrong_route_filtered(self):
        self.assertEqual(normalize_summary(sample_payload(), origin="ARN", destination="HND"), [])

    def test_unknown_payload_rejected(self):
        with self.assertRaises(ProviderError):
            normalize_summary({"wrong": []}, origin="ARN", destination="JFK")

    def test_no_key_no_network(self):
        with self.assertRaises(ProviderError):
            fetch_cached_awards("", "ARN", "JFK", date(2027, 1, 1), date(2027, 2, 1),
                                opener=lambda *_args, **_kwargs: self.fail("unexpected network"))

    def test_mock_http_query_and_secret_header(self):
        captured = {}
        def opener(request, timeout):
            captured["url"] = request.full_url
            captured["key"] = request.get_header("Partner-authorization")
            return MockResponse(json.dumps(sample_payload()).encode())
        rows, partial = fetch_cached_awards("secret-testing-key", "ARN", "JFK",
                                            date(2027, 3, 1), date(2027, 3, 31), opener=opener)
        self.assertEqual(len(rows), 1)
        self.assertFalse(partial)
        self.assertIn("sources=eurobonus", captured["url"])
        self.assertEqual(captured["key"], "secret-testing-key")

    def test_auth_failure_does_not_expose_secret(self):
        def opener(request, timeout):
            raise HTTPError(request.full_url, 401, "bad secret", {}, None)
        with self.assertRaises(ProviderError) as err:
            fetch_cached_awards("super-private", "ARN", "JFK",
                                date(2027, 1, 1), date(2027, 2, 1), opener=opener)
        self.assertNotIn("super-private", str(err.exception))

    def test_cap_detected(self):
        payload = {"data": [] , "hasMore": True}
        def opener(request, timeout):
            return MockResponse(json.dumps(payload).encode())
        _, partial = fetch_cached_awards("key", "ARN", "JFK",
                                         date(2027, 1, 1), date(2027, 2, 1), opener=opener)
        self.assertTrue(partial)


if __name__ == "__main__":
    unittest.main()
