"""Run from the checkout as python -m research.boundary.build."""
import json
from pathlib import Path

from witness.score import read, report
from .audit import audit


def build(root):
    summary={}
    for file in sorted(root.glob("*.jsonl.gz")):
        name=file.name.split(".")[0]
        panel="full" if name=="qwen" else "primary"
        rows=list(read(file,panel))
        (root/f"{name}.scores.json").write_text(json.dumps(rows, separators=(",",":"))+"\n",encoding="utf8")
        summary[name]={"audit":audit(file,rows),"cells":report(file,panel)}
    (root/"summary.json").write_text(json.dumps(summary, indent=2)+"\n",encoding="utf8")
    return summary


if __name__=="__main__":
    for name,result in build(Path(__file__).parent).items():
        cell=result["cells"]["0-1-64-0"]
        print(name,result["audit"],cell["correct"],cell["denied"],cell["paired"])
