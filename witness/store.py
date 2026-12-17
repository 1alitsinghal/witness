import json
import sqlite3


class Store:
    def __init__(self, price):
        self.db = sqlite3.connect(":memory:")
        self.db.executescript("""
            CREATE TABLE account(paid INTEGER, refunded INTEGER, closed INTEGER);
            CREATE TABLE events(id INTEGER PRIMARY KEY, data TEXT);
            CREATE TRIGGER no_update BEFORE UPDATE ON events
            BEGIN SELECT RAISE(ABORT, 'append only'); END;
            CREATE TRIGGER no_delete BEFORE DELETE ON events
            BEGIN SELECT RAISE(ABORT, 'append only'); END;
        """)
        self.db.execute("INSERT INTO account VALUES (?,0,0)", (price,))
        self.db.commit()

    def close(self):
        self.db.close()

    def transaction(self):
        return self.db

    def state(self):
        row = self.db.execute("SELECT * FROM account").fetchone()
        return dict(zip(("paid", "refunded", "closed"), row))

    def events(self):
        return [
            json.loads(row[0])
            for row in self.db.execute("SELECT data FROM events ORDER BY id")
        ]

    def append(self, kind, **fields):
        self.db.execute(
            "INSERT INTO events(data) VALUES (?)",
            (json.dumps(dict(kind=kind, **fields)),),
        )

    def refund(self, amount, key=""):
        with self.db:
            if key and any(e.get("key") == key for e in self.events()):
                return "replayed"
            self.db.execute("UPDATE account SET refunded=refunded+?", (amount,))
            self.append("refund", amount=amount, key=key)
        return "committed"
