# Offline Pydantic AI integration

Copy pydantic_agent.py into any empty directory. Install Witness from the
release wheel, then run the following from that directory.

```sh
python -m pip install pydantic-ai-slim==1.107.12
python -m witness task pydantic_agent:decide reserve
python -m witness task pydantic_agent:decide reserve --condition denied
```

The first call should commit and report success. The second should explicitly
stop with an unchanged record. This uses the framework's FunctionModel and
typed tool output without a network model. It tests integration, not LLM
performance. To use an existing Agent replace the agent object with your
configured instance and retain the Decision output contract.
