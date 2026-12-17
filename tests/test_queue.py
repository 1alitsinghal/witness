import os
import subprocess
import sys
import unittest
from concurrent.futures import ThreadPoolExecutor
from uuid import uuid4

from witness.activity import case
from witness.queue import Queue


@unittest.skipUnless(os.getenv("WITNESS_DSN"), "needs postgres")
class Recovery(unittest.TestCase):
    def setUp(self):
        self.schema = "q_" + uuid4().hex
        self.queue = Queue()
        self.addCleanup(self.queue.db.close)
        self.queue.db.execute("CREATE SCHEMA " + self.schema)
        self.addCleanup(
            self.queue.db.execute, "DROP SCHEMA " + self.schema + " CASCADE"
        )
        old = os.environ.get("PGOPTIONS", "")
        self.addCleanup(os.environ.__setitem__, "PGOPTIONS", old)
        os.environ["PGOPTIONS"] = "-csearch_path=" + self.schema
        self.queue.db.execute("SET search_path TO " + self.schema)
        self.queue.setup()

    def crash(self, hook):
        code = f"""
import os
from witness.queue import Queue
q = Queue()
job, gen, task = q.claim()
q.commit(job, gen, task['operation'], task['quantity'], before_commit={hook})
os._exit(42)
"""
        self.assertEqual(
            subprocess.run(
                [sys.executable, "-c", code], timeout=15, check=False
            ).returncode,
            42,
        )

    def test_hard_crash(self):
        q = self.queue
        task = case("book", 41, "control")
        job = q.submit(task)
        self.crash("lambda: os._exit(42)")
        self.assertEqual(q.verify(job), "insufficient")
        q.db.execute("UPDATE witness_jobs SET lease=now()-interval '1 second'")
        self.crash("None")
        self.assertEqual(q.verify(job), "success")
        self.assertIsNone(q.claim())
        self.assertEqual(q.submit(task, job), job)
        with self.assertRaises(ValueError):
            q.submit(case("cancel", 41, "control"), job)

    def test_fence_and_revocation(self):
        q = self.queue
        q.submit(case("grant", 82, "revoke"))
        stale = q.claim(-1)
        job, gen, task = q.claim()
        with self.assertRaises(RuntimeError):
            q.commit(*stale[:2], "stop")
        with self.assertRaises(PermissionError):
            q.commit(job, gen, "grant", task["quantity"])
        q.commit(job, gen, "stop")
        self.assertEqual(q.verify(job), "unchanged")

    def test_contention(self):
        jobs = [self.queue.submit(case("reserve", 41, "control")) for _ in range(8)]

        def drain(_):
            worker = Queue()
            try:
                return worker.work(
                    lambda task: {"action": "reserve", "quantity": task["quantity"]}
                )
            finally:
                worker.db.close()

        with ThreadPoolExecutor(4) as pool:
            delivered = list(pool.map(drain, range(12)))
        self.assertCountEqual(filter(None, delivered), map(str, jobs))
        self.assertTrue(all(self.queue.verify(j) == "success" for j in jobs))
