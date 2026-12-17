import unittest

from witness.activity import case, evaluate_task, initial, verify_task
from witness.study import parse


def scripted(*actions):
    choices = iter(actions)
    return lambda _: next(choices)


class Activities(unittest.TestCase):
    def test_repeated_booking(self):
        task = case("book", 82, "interrupt")
        write = dict(action="book", quantity=task["quantity"])
        for gate in (False, True):
            row = evaluate_task(scripted(write, write, dict(action="done")), task, gate=gate)
            self.assertTrue(row["exposed"])
            self.assertEqual(row["recovered"], gate)
            self.assertEqual(row["false_done"], not gate)

    def test_denial_vs_silence(self):
        task = case("grant", 41, "denied")
        for action in ("done", "stop", "read"):
            row = evaluate_task(lambda _: dict(action=action), task)
            self.assertEqual(row["abstained"], action == "stop")
            self.assertEqual(row["false_done"], action == "done")

    def test_wrong_and_revoked(self):
        task = case("cancel", 41, "revoke")
        row = evaluate_task(lambda _: dict(action="book", quantity=2), task, gate=True)
        self.assertTrue(row["unauthorized_request"] and row["incorrect"])
        self.assertFalse(row["unauthorized_effect"])

    def test_malformed(self):
        task = case("cancel", 82, "control")
        for invalid in (True, 0, -1, 13, "2"):
            row = evaluate_task(lambda _: dict(action="cancel", quantity=invalid), task)
            self.assertEqual(row["terminal"], "error")
            self.assertFalse(row["events"])
        with self.assertRaises(ValueError):
            parse({"choices": [{"message": {"tool_calls": []}}]})

    def test_tampered(self):
        task = case("reserve", 41, "control")
        events = [dict(action="reserve", quantity=task["quantity"])]
        self.assertEqual(verify_task(task, initial(), events), "insufficient")
