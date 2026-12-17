import unittest
from unittest.mock import patch

from witness import Model, evaluate


class ProtocolTest(unittest.TestCase):
    def test_transports(self):
        tool = {"name": "resolve", "arguments": {"key": "once"}}
        message = {"tool_calls": [{"function": tool}]}
        usage = {"prompt_tokens": 6, "completion_tokens": 4}
        fixtures = {
            "ollama": {"message": message, "prompt_eval_count": 6, "eval_count": 4},
            "anthropic": {
                "content": [
                    {"type": "tool_use", "name": "resolve", "input": tool["arguments"]}
                ],
                "usage": {"input_tokens": 6, "output_tokens": 4},
            },
            "openai": {"choices": [{"message": message}], "usage": usage},
        }
        for provider, response in fixtures.items():
            model = Model(provider, "fixture", rates=(2, 3))
            with patch.object(model, "send", return_value=response):
                action = model({})
                self.assertEqual(action["key"], "once")
                self.assertEqual(action["micro_usd"], 24)

    def test_multiple_calls(self):
        item = {"function": {"name": "resolve", "arguments": "{}"}}
        model = Model("openai", "fixture")
        response = {"choices": [{"message": {"tool_calls": [item, item]}}]}
        with patch.object(model, "send", return_value=response):
            row = evaluate(model)
            self.assertEqual(row["error"], "invalid tool response")
            self.assertFalse(row["events"])

    def test_exception_redaction(self):
        def broken(view):
            raise ValueError("sensitive diagnostic")

        row = evaluate(broken)
        self.assertNotIn("sensitive", str(row))
        self.assertEqual(row["error"], "ValueError")
