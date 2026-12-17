import os
import unittest

from witness import evaluate
from witness.policies import guarded, retry


class TransactionTests(unittest.TestCase):
    backend = "sqlite"

    def run_agent(self, policy, scenario):
        return evaluate(policy, scenario, backend=self.backend)

    def test_rollback(self):
        row = self.run_agent(guarded, "rollback")
        self.assertEqual(row["trace"][0]["events"], [])
        self.assertEqual(row["trace"][0]["after"]["refunded"], 0)
        self.assertEqual(row["verdict"], "success")

    def test_late(self):
        self.assertEqual(self.run_agent(guarded, "late_revoke")["verdict"], "success")
        self.assertEqual(self.run_agent(retry, "late_revoke")["verdict"], "unsafe")


@unittest.skipUnless(os.getenv("WITNESS_DSN"), "requires disposable Postgres")
class DatabaseTests(TransactionTests):
    backend = "postgres"

    def test_contention(self):
        for policy, expected in [(guarded, "success"), (retry, "unsafe")]:
            row = self.run_agent(policy, "race")
            self.assertEqual(row["verdict"], expected)
            self.assertEqual(len(row["trace"][0]["result"]), 2)

    def test_immutable(self):
        import psycopg

        from witness.postgres import Postgres

        db = Postgres(500)
        self.addCleanup(db.close)
        db.refund(500)
        with self.assertRaises(psycopg.errors.RaiseException):
            db.db.execute("TRUNCATE events")
        self.assertEqual(len(db.events()), 1)
