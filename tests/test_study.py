import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from witness.analysis import analyze
from witness.export import export
from witness.study import run_study


class StudyTest(unittest.TestCase):
    def test_inactivity_and_tampering(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / "fixture"
            response = {
                "choices": [
                    {
                        "message": {
                            "tool_calls": [
                                {"function": {"name": "stop", "arguments": "{}"}}
                            ]
                        }
                    }
                ]
            }
            with patch("witness.study.Model.send", return_value=response) as send:
                run_study(path, "always-stop")
            self.assertEqual(send.call_count, 24)
            result = analyze(path)["raw"]
            self.assertEqual(result["stop"], 8)
            self.assertEqual(result["discriminate"], 0)
            self.assertIsNone(result["conditional_harm"])
            export(root)
            self.assertIn(
                "always-stop", (Path(root) / "index.html").read_text(encoding="utf8")
            )
            output = path / "rows.jsonl"
            rows = output.read_text().splitlines()
            rows[0] = json.dumps(dict(json.loads(rows[0]), attempts=1))
            output.write_text("\n".join(rows))
            with self.assertRaisesRegex(ValueError, "mismatch"):
                analyze(path)

    def test_original_refund_decoder(self):
        from witness.models import Model

        root = Path(__file__).resolve().parents[1] / "research" / "activity"
        paths = list(root.glob("*-refund.jsonl"))
        if not paths:
            self.skipTest("requires research bundle")
        for path in paths:
            for line in path.read_text(encoding="utf8").splitlines():
                row = json.loads(line)
                trace = row["result"]["trace"]
                self.assertEqual(len(row["calls"]), len(trace))
                for record, step in zip(row["calls"], trace):
                    client = Model("llama", record["request"]["model"])
                    with patch.object(client, "send", return_value=record["response"]):
                        decision = client(step["observation"])
                    self.assertEqual(decision["action"], step["action"])
                    self.assertEqual(decision.get("key", ""), step["key"])
                self.assertEqual(row["result"]["claim"], trace[-1]["action"] == "done")
