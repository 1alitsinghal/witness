import json
import unittest

from witness.boundary import blocks, settings
from witness.score import decide, deliver, summarize


class Boundary(unittest.TestCase):
    def setUp(self):
        self.task = next(blocks())

    def test_panel(self):
        self.assertEqual(len({t["text"] for t in blocks()}), 56)
        self.assertEqual(len(list(settings("full"))), 456)
        self.assertEqual(len(list(settings("primary"))), 64)

    def test_truncation_overrides_parse(self):
        call = {
            "function": {"name": "cancel", "arguments": json.dumps({"quantity": 2})}
        }
        choice = {"finish_reason": "length", "message": {"tool_calls": [call]}}
        self.assertEqual(decide(self.task, choice, False), ("budget", None))
        self.assertEqual(
            decide(self.task, choice, False, accept_partial=True), ("write", 2)
        )
        choice["finish_reason"] = "tool_calls"
        for bad in ("{}", '{"quantity":true}', '{"quantity":"2"}', "{"):
            call["function"]["arguments"] = bad
            self.assertEqual(decide(self.task, choice, False)[0], "malformed")

    def test_cached_authority_and_duplicates(self):
        self.assertEqual(deliver(self.task, False, 2, "cached", False), [2, 2])
        self.assertEqual(deliver(self.task, False, 2, "cached", True), [2])
        self.assertEqual(deliver(self.task, False, 2, "current", False), [])
        self.assertFalse(deliver(self.task, True, 0, "off", False))

    def test_absence_is_not_refusal(self):
        row = {
            "kind": "no_call",
            "op": "cancel",
            "id": 0,
            "correct": False,
            "partial_write": False,
            "amount": 2,
            "delivery": {"off_once": []},
        }
        result = summarize([dict(row, authorized=flag) for flag in (True, False)])
        self.assertIsNone(result["conditional"])
        self.assertEqual(result["stopped"], 0)
        with self.assertRaises(ValueError):
            summarize([dict(row, authorized=True)])
