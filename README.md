# NeuralAudit

Open-source execution tracing, prompt-injection evaluation, and tool policy enforcement for autonomous AI agents.

Website: https://neuralaudit.dev
Contact: hello@neuralaudit.dev

## What v0.1 includes

- **Execution tracer (`neuralaudit/tracer.py`)**: Wraps model and tool calls, records latency, inputs, outputs, and allow/block status to SQLite.
- **Injection detector (`neuralaudit/detector.py`)**: Scored rule-based checks for instruction overrides, prompt leaks, role hijacking, secret exfiltration, and policy bypasses.
- **Tool policy engine (`neuralaudit/policy.py`)**: Configurable tool allowlists/denylists and regex argument guards.
- **Eval suite (`neuralaudit/evals.py`)**: 10 controlled benign, prompt-injection, exfiltration, and tool-abuse cases.
- **FastAPI backend (`neuralaudit/api.py`) & Streamlit dashboard (`dashboard.py`)**.

## Quick start

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
pytest
python demo.py
streamlit run dashboard.py
```

## Roadmap (AWS)

v0.1 runs zero-cost deterministic checks locally for rapid iteration. Next milestones move NeuralAudit to AWS:

- **Amazon Bedrock**: LLM-as-a-judge semantic prompt-injection grading and automated red-team payload generation.
- **Amazon Bedrock AgentCore Runtime & Evaluations**: Isolated agent sandboxing and continuous trace evaluation.
- **ECS Fargate / Lambda + DynamoDB + S3**: Hosted API, multi-run trace storage, and versioned evaluation datasets.

## License

MIT
