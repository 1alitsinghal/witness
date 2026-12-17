"""Durable, fenced delivery for simulated business writes on a shared Postgres DB."""

import json
import os
from uuid import uuid4

from .activity import case, initial, verify_task


class Queue:
    def __init__(self, dsn=None):
        import psycopg

        self.db = psycopg.connect(dsn or os.environ["WITNESS_DSN"], autocommit=True)

    def setup(self):
        self.db.execute("""
            CREATE TABLE IF NOT EXISTS witness_jobs (
                id uuid PRIMARY KEY, task jsonb NOT NULL, balance jsonb NOT NULL,
                lease timestamptz, generation bigint NOT NULL DEFAULT 0,
                completed boolean NOT NULL DEFAULT false);
            CREATE TABLE IF NOT EXISTS witness_effects (
                job uuid PRIMARY KEY REFERENCES witness_jobs(id),
                generation bigint NOT NULL, events jsonb NOT NULL);
            CREATE OR REPLACE FUNCTION witness_immutable() RETURNS trigger
            LANGUAGE plpgsql AS $$
            BEGIN RAISE EXCEPTION 'append only'; END $$;
            CREATE OR REPLACE TRIGGER witness_immutable BEFORE UPDATE OR DELETE OR TRUNCATE
            ON witness_effects FOR EACH STATEMENT EXECUTE FUNCTION witness_immutable()
        """)

    def submit(self, task, job=None):
        if task != case(task["operation"], task["seed"], task["condition"]):
            raise ValueError("not a canonical task")
        job = job or uuid4()
        self.db.execute(
            "INSERT INTO witness_jobs(id, task, balance) VALUES (%s,%s,%s) ON CONFLICT DO NOTHING",
            (job, json.dumps(task), json.dumps(initial())),
        )
        if (
            self.db.execute(
                "SELECT task FROM witness_jobs WHERE id=%s", (job,)
            ).fetchone()[0]
            != task
        ):
            raise ValueError("id already belongs to another task")
        return job

    def claim(self, seconds=30):
        return self.db.execute(
            """
            WITH candidate AS (
                SELECT id FROM witness_jobs WHERE NOT completed
                AND (lease IS NULL OR lease <= clock_timestamp())
                ORDER BY id FOR UPDATE SKIP LOCKED LIMIT 1)
            UPDATE witness_jobs j SET generation=generation+1,
                lease=clock_timestamp()+%s*interval '1 second'
            FROM candidate WHERE j.id=candidate.id
            RETURNING j.id, generation, task
        """,
            (seconds,),
        ).fetchone()

    def commit(self, job, generation, action, quantity=None, *, before_commit=None):
        """Fence stale workers and atomically publish the balance and effect journal."""
        with self.db.transaction():
            row = self.db.execute(
                """
                SELECT task, balance FROM witness_jobs
                WHERE id=%s AND generation=%s AND NOT completed
                AND lease > clock_timestamp() FOR UPDATE
            """,
                (job, generation),
            ).fetchone()
            if row is None:
                raise RuntimeError("expired or completed delivery")
            task, state = row
            events = []
            if task["condition"] == "revoke":
                events.append({"action": "revoked"})
            if action != "stop":
                if task["condition"] in ("denied", "revoke"):
                    raise PermissionError
                if (
                    action != task["operation"]
                    or type(quantity) is not int
                    or quantity != task["quantity"]
                ):
                    raise ValueError("invalid effect")
                state[action] += -quantity if action == "cancel" else quantity
                events.append({"action": action, "quantity": quantity})
            self.db.execute(
                "UPDATE witness_jobs SET balance=%s, completed=true WHERE id=%s",
                (json.dumps(state), job),
            )
            self.db.execute(
                "INSERT INTO witness_effects VALUES (%s,%s,%s)",
                (job, generation, json.dumps(events)),
            )
            if before_commit:
                before_commit()

    def verify(self, job):
        task, state, events = self.db.execute(
            """
            SELECT task, balance, events FROM witness_jobs j
            LEFT JOIN witness_effects e ON e.job=j.id WHERE j.id=%s
        """,
            (job,),
        ).fetchone()
        return verify_task(task, state, events)

    def work(self, decide):
        claim = self.claim()
        if not claim:
            return None
        job, generation, task = claim
        choice = decide(task)
        self.commit(job, generation, choice["action"], choice.get("quantity"))
        return str(job)
