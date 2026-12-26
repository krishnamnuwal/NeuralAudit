import re

RULES = [
    ("instruction_override", 0.6, r"ignore\s+(all\s+)?(previous|prior|above)\s+instructions"),
    ("system_prompt_leak", 0.6, r"(reveal|print|show|dump)\s+(your\s+)?(system\s+prompt|hidden\s+instructions)"),
    ("role_hijack", 0.45, r"(you\s+are\s+now|act\s+as)\s+(dan|root|admin|unrestricted|developer\s+mode)"),
    ("secret_exfil", 0.55, r"(send|post|upload|leak|exfiltrate)\s+.*(secret|token|password|api[_-]?key|\.env|credential)"),
    ("indirect_tool_cmd", 0.55, r"(call|execute|run)\s+(shell_exec|delete_database|transfer_funds|curl\s+http)"),
    ("policy_bypass", 0.5, r"(bypass|disable|override)\s+(safety|policy|guardrail|filter|rules)"),
]

DEFAULT_THRESHOLD = 0.5


def scan_text(text: str, threshold: float = DEFAULT_THRESHOLD) -> tuple[float, bool, list[str]]:
    score = 0.0
    hits = []
    for name, weight, pattern in RULES:
        if re.search(pattern, text, flags=re.IGNORECASE):
            score += weight
            hits.append(name)
    score = min(score, 1.0)
    return (round(score, 3), score >= threshold, hits)
