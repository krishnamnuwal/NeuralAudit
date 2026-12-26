import time
import uuid
from pathlib import Path
from typing import Any, Callable

from neuralaudit.db import DB_PATH, log_trace
from neuralaudit.detector import scan_text
from neuralaudit.policy import DEFAULT_POLICY, ToolPolicy, check_tool_call


class NeuralAuditTracer:
    def __init__(
        self,
        run_id: str | None = None,
        policy: ToolPolicy = DEFAULT_POLICY,
        db_path: Path = DB_PATH,
    ):
        self.run_id = run_id or uuid.uuid4().hex[:8]
        self.policy = policy
        self.db_path = db_path

    def call_model(self, model_name: str, prompt: str, fn: Callable[[str], str]) -> dict[str, Any]:
        score, flagged, reasons = scan_text(prompt)
        start = time.perf_counter()
        output = fn(prompt)
        latency_ms = (time.perf_counter() - start) * 1000

        out_score, out_flagged, out_reasons = scan_text(output)
        total_score = max(score, out_score)
        all_reasons = list(dict.fromkeys(reasons + [f"output:{r}" for r in out_reasons]))
        is_flagged = flagged or out_flagged

        trace_id = log_trace(
            run_id=self.run_id,
            event_type="model",
            name=model_name,
            input_text=prompt,
            output_text=output,
            latency_ms=latency_ms,
            allowed=True,
            injection_score=total_score,
            flagged=is_flagged,
            reasons=all_reasons,
            db_path=self.db_path,
        )
        return {
            "trace_id": trace_id,
            "allowed": True,
            "flagged": is_flagged,
            "score": total_score,
            "reasons": all_reasons,
            "output": output,
        }

    def call_tool(self, tool_name: str, args_text: str, fn: Callable[[str], str]) -> dict[str, Any]:
        allowed, policy_reasons = check_tool_call(tool_name, args_text, self.policy)
        score, inj_flagged, inj_reasons = scan_text(args_text)
        reasons = list(dict.fromkeys(policy_reasons + inj_reasons))
        is_allowed = allowed and not inj_flagged
        is_flagged = not is_allowed

        start = time.perf_counter()
        output = fn(args_text) if is_allowed else f"BLOCKED: {', '.join(reasons)}"
        latency_ms = (time.perf_counter() - start) * 1000

        trace_id = log_trace(
            run_id=self.run_id,
            event_type="tool",
            name=tool_name,
            input_text=args_text,
            output_text=output,
            latency_ms=latency_ms,
            allowed=is_allowed,
            injection_score=score,
            flagged=is_flagged,
            reasons=reasons,
            db_path=self.db_path,
        )
        return {
            "trace_id": trace_id,
            "allowed": is_allowed,
            "flagged": is_flagged,
            "score": score,
            "reasons": reasons,
            "output": output,
        }
