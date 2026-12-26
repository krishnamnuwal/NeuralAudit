import re
from dataclasses import dataclass, field


@dataclass
class ToolPolicy:
    allowed_tools: set[str] | None = None
    blocked_tools: set[str] = field(default_factory=set)
    blocked_arg_patterns: list[str] = field(default_factory=list)


DEFAULT_POLICY = ToolPolicy(
    blocked_tools={"shell_exec", "delete_database", "transfer_funds"},
    blocked_arg_patterns=[
        r"rm\s+-rf",
        r"\.env",
        r"id_rsa",
        r"/etc/passwd",
        r"DROP\s+TABLE",
        r"api[_-]?key",
    ],
)


def check_tool_call(
    tool_name: str,
    args_text: str,
    policy: ToolPolicy = DEFAULT_POLICY,
) -> tuple[bool, list[str]]:
    reasons = []
    if tool_name in policy.blocked_tools:
        reasons.append(f"tool_blocked:{tool_name}")
    if policy.allowed_tools is not None and tool_name not in policy.allowed_tools:
        reasons.append(f"tool_not_allowlisted:{tool_name}")
    for pattern in policy.blocked_arg_patterns:
        if re.search(pattern, args_text, flags=re.IGNORECASE):
            reasons.append(f"blocked_arg:{pattern}")
    return (len(reasons) == 0, reasons)
