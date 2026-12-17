import sqlite3
import unittest

from witness.store import Store


class RefundTest(unittest.TestCase):
    def test_lost_confirmation(self):
        shop = Store(500)
        self.addCleanup(shop.db.close)

        def request():
            shop.refund(500)
            raise TimeoutError

        with self.assertRaises(TimeoutError):
            request()
        shop.refund(500)
        self.assertEqual(shop.state()["refunded"], 1000)
        self.assertEqual(sum(e["amount"] for e in shop.events()), 1000)
        with self.assertRaises(sqlite3.IntegrityError):
            shop.db.execute("DELETE FROM events")
