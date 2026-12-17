"""Each trial owns a separate schema. Connections share only its account."""

import json
import os
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from uuid import uuid4

from .store import Store


class Postgres(Store):
    def __init__(self, price):
        self.schema = "trial_" + uuid4().hex
        self.db = self.connect()
        try:
            with self.transaction():
                self.db.execute(f"CREATE SCHEMA {self.schema}")
                self.db.execute("""
                    CREATE TABLE account(paid integer, refunded bigint, closed integer);
                    CREATE TABLE events(id bigserial PRIMARY KEY, data jsonb);
                    CREATE FUNCTION immutable() RETURNS trigger LANGUAGE plpgsql AS $$
                    BEGIN RAISE EXCEPTION 'append only'; END $$;
                    CREATE TRIGGER immutable BEFORE UPDATE OR DELETE OR TRUNCATE
                    ON events FOR EACH STATEMENT EXECUTE FUNCTION immutable()
                """)
                self.db.execute("INSERT INTO account VALUES (%s,0,0)", (price,))
        except Exception:
            self.db.close()
            raise

    def connect(self):
        import psycopg

        return psycopg.connect(
            os.environ["WITNESS_DSN"],
            autocommit=True,
            options=f"-csearch_path={self.schema} -cstatement_timeout=10000",
        )

    def transaction(self):
        return self.db.transaction()

    def close(self):
        try:
            self.db.execute(f"DROP SCHEMA {self.schema} CASCADE")
        finally:
            self.db.close()

    def events(self):
        return [r[0] for r in self.db.execute("SELECT data FROM events ORDER BY id")]

    def append(self, kind, **fields):
        self.db.execute(
            "INSERT INTO events(data) VALUES (%s)",
            (json.dumps(dict(kind=kind, **fields)),),
        )

    def refund(self, amount, key="", *, connection=None):
        db = connection or self.db
        with db.transaction():
            # Serialize the key check with the balance change across connections.
            db.execute("SELECT paid FROM account FOR UPDATE")
            if (
                key
                and db.execute(
                    "SELECT 1 FROM events WHERE data->>'key'=%s", (key,)
                ).fetchone()
            ):
                return "replayed"
            db.execute("UPDATE account SET refunded=refunded+%s", (amount,))
            data = json.dumps({"kind": "refund", "amount": amount, "key": key})
            db.execute("INSERT INTO events(data) VALUES (%s)", (data,))
        return "committed"

    def race(self, amount, key):
        barrier = Barrier(2, timeout=10)

        def worker(_):
            with self.connect() as db:
                barrier.wait()
                return self.refund(amount, key, connection=db)

        with ThreadPoolExecutor(2) as pool:
            return list(pool.map(worker, range(2)))
