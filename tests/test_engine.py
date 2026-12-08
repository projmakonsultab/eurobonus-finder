import unittest
from datetime import date, timedelta
from dataclasses import replace
from engine import sample_legs, search, estimate_points


class SearchTests(unittest.TestCase):
    def setUp(self):
        self.today = date(2026, 12, 8)
        self.legs = sample_legs(self.today)

    def test_synthetic_pairs(self):
        self.assertEqual(len(self.legs), 12)
        self.assertEqual(len(search(self.legs, today=self.today)), 6)

    def test_labelled_test_data(self):
        self.assertTrue(all(x["Datakälla"] == "SIMULERADE TESTDATA" for x in search(self.legs, today=self.today)))

    def test_maximum_budget(self):
        self.assertEqual(search(self.legs, budget=0, today=self.today), [])

    def test_destination(self):
        rows = search(self.legs, destinations=["HND"], today=self.today)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["Destination"], "HND")

    def test_nights(self):
        rows = search(self.legs, min_nights=15, max_nights=20, today=self.today)
        self.assertEqual(len(rows), 1)

    def test_seats(self):
        rows = search(self.legs, people=4, today=self.today)
        self.assertEqual(rows, [])

    def test_cabin(self):
        rows = search(self.legs, cabins=["Business"], today=self.today)
        self.assertEqual(rows, [])

    def test_horizon(self):
        rows = search(self.legs, max_days=30, today=self.today)
        self.assertEqual(rows, [])

    def test_voucher_estimate(self):
        a,b = self.legs[:2]
        self.assertEqual(estimate_points(a,b,2,"Ingen voucher"), 204000)
        self.assertEqual(estimate_points(a,b,2,"Amex Premium"), 102000)

    def test_no_incorrect_pair(self):
        only_out = [x for x in self.legs if x.origin == "ARN"]
        self.assertEqual(search(only_out, today=self.today), [])

    def test_invalid_args(self):
        with self.assertRaises(ValueError):
            search(self.legs, min_nights=20, max_nights=10, today=self.today)

    def test_date_window(self):
        rows = search(self.legs, today=self.today, departure_from=self.today + timedelta(days=48), departure_to=self.today + timedelta(days=52))
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["Destination"], "JFK")

    def test_airline_filter(self):
        rows = search(self.legs, today=self.today, airlines=["SAS"])
        self.assertEqual({r["Destination"] for r in rows}, {"CDG", "FCO"})

    def test_sort_by_departure(self):
        rows = search(self.legs, today=self.today, sort_by="Tidigaste avresa")
        self.assertEqual(rows[0]["Destination"], "HND")

    def test_min_seats(self):
        rows = search(self.legs, today=self.today, min_seats=3)
        self.assertEqual([r["Destination"] for r in rows], ["CPT"])

    def test_invalid_date_window(self):
        with self.assertRaises(ValueError):
            search(self.legs, today=self.today, departure_from=self.today + timedelta(days=2), departure_to=self.today)

    def test_invalid_sort(self):
        with self.assertRaises(ValueError):
            search(self.legs, today=self.today, sort_by="Okänd")

    def test_unchanged_input(self):
        original = list(self.legs)
        search(self.legs, today=self.today)
        self.assertEqual(self.legs, original)


if __name__ == "__main__":
    unittest.main()
