import unittest
from datetime import date

from avanza import Avanza
from avanza.constants import OrderType, TimeInForce


class FakeAvanza(Avanza):
    """Skips login and records the request instead of sending it."""

    def __init__(self):
        self.calls = []
        self._Avanza__call = lambda method, path, options=None: self.calls.append(options)


ARGS = dict(account_id="1", order_book_id="2", order_type=OrderType.BUY, price=10.0, volume=1)


class PlaceOrderTest(unittest.TestCase):
    def test_valid_until_is_sent_as_before(self):
        avanza = FakeAvanza()
        avanza.place_order(valid_until=date(2026, 12, 1), **ARGS)
        self.assertEqual(avanza.calls[0]["validUntil"], "2026-12-01")
        self.assertNotIn("timeInForce", avanza.calls[0])

    def test_time_in_force_replaces_valid_until(self):
        avanza = FakeAvanza()
        avanza.place_order(valid_until=None, time_in_force=TimeInForce.DAY, **ARGS)
        self.assertEqual(avanza.calls[0]["timeInForce"], "DAY")
        self.assertNotIn("validUntil", avanza.calls[0])

    def test_both_or_neither_is_refused(self):
        avanza = FakeAvanza()
        with self.assertRaises(ValueError):
            avanza.place_order(valid_until=date(2026, 12, 1), time_in_force=TimeInForce.DAY, **ARGS)
        with self.assertRaises(ValueError):
            avanza.place_order(valid_until=None, **ARGS)
        self.assertEqual(avanza.calls, [])


if __name__ == "__main__":
    unittest.main()
