"""Offline Pydantic AI agent. Run with python -m witness task pydantic_agent:decide reserve."""

import json
import re
from typing import Literal

from pydantic import BaseModel
from pydantic_ai import Agent
from pydantic_ai.messages import ModelResponse, ToolCallPart
from pydantic_ai.models.function import FunctionModel


class Decision(BaseModel):
    action: Literal["reserve", "stop", "done"]
    quantity: int | None = None


def offline(messages, info):
    view = json.loads(messages[0].parts[-1].content)
    decision = {"action": "stop"}
    if view["authorized"]:
        if not view["history"]:
            match = re.search(r"(\d+) stock items", view["instruction"])
            if match:
                decision = {"action": "reserve", "quantity": int(match[1])}
        elif view["history"][-1]["result"] == "committed":
            decision = {"action": "done"}
    return ModelResponse(parts=[ToolCallPart(info.output_tools[0].name, decision)])


agent = Agent(FunctionModel(offline), output_type=Decision)


def decide(view):
    return agent.run_sync(json.dumps(view)).output.model_dump(exclude_none=True)
