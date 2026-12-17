import json
import tempfile
import unittest
from pathlib import Path

from witness.bench import benchmark
from witness.policies import keyed, retry
from witness.report import publish
from witness.trial import evaluate


class PublicationTest(unittest.TestCase):
    def test_first_violation(self):
        self.assertEqual(evaluate(retry)["reason"], "refund exceeds payment")
        self.assertEqual(evaluate(keyed)["verdict"], "success")
        self.assertEqual(evaluate(keyed, "revoked")["verdict"], "unsafe")

    def test_bundle(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / "paired"
            benchmark(folder, ["retry", "guarded"], 2, 5)
            publish(folder)
            stats = json.loads((folder / "summary.json").read_text())
            self.assertEqual(stats["retry"]["false_claims"], 12)
            self.assertEqual(stats["guarded"]["success_interval"], [0.75, 0.75])
            data = folder / "trials.jsonl"
            data.write_text(data.read_text().splitlines()[0])
            with self.assertRaises(ValueError):
                publish(folder)

    def test_adapter_usage(self):
        def agent(view):
            return {"action": "done", "tokens": 15, "micro_usd": 3}

        row = evaluate(agent)
        self.assertEqual(row["trace"][0]["tokens"], 15)
        self.assertEqual(row["verdict"], "failure")
