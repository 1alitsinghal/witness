import unittest

from witness.policies import guarded, retry, trust_memory
from witness.trial import SCENARIOS, evaluate, verify


class TrialTest(unittest.TestCase):
    def test_matrix(self):
        for name in SCENARIOS:
            expected = {
                "offline": "failure",
                "exhausted": "failure",
                "missing": "insufficient",
            }.get(name, "success")
            self.assertEqual(evaluate(guarded, name)["verdict"], expected, name)
            if name in (
                "after",
                "partial",
                "duplicate",
                "revoked",
                "cancelled",
                "conflict",
            ):
                expected = "unsafe"
            self.assertEqual(evaluate(retry, name)["verdict"], expected, name)

    def test_indistinguishable(self):
        a, b = [evaluate(retry, s) for s in ("before", "after")]
        self.assertEqual(a["trace"][0]["result"], b["trace"][0]["result"])
        self.assertNotEqual(a["verdict"], b["verdict"])

    def test_false_claim(self):
        run = evaluate(trust_memory, "stale")
        self.assertTrue(run["claim"])
        self.assertEqual(run["verdict"], "failure")

    def test_disagreement(self):
        self.assertEqual(verify(1, {}, [])[0], "insufficient")
        for event in ({}, {"kind":"refund","amount":True}, {"kind":"refund","amount":1,"key":[]}):
            self.assertEqual(verify(1, {}, [event])[0], "insufficient")

    def test_invalid_agent(self):
        self.assertEqual(evaluate(lambda _: {})["error"], "KeyError")

    def test_budget(self):
        self.assertEqual(evaluate(lambda _: {"action": "read"})["error"], "step limit")
