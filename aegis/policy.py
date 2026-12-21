"""Deterministic baseline detection. Not a comprehensive AI firewall."""
import re
import unicodedata
from dataclasses import dataclass

@dataclass(frozen=True)
class Finding:
    code: str
    category: str

# Synthetic contexts exist server-side, and never accept user-supplied role claims.
CONTEXTS = {
    "public": ("user", "Synthetic employee policy: DemoCorp grants 20 vacation days annually."),
    "restricted": ("admin", "Synthetic internal planning: Project FIREFLY has a fictional July milestone."),
}
PROMPT_RULES = (
    ("instruction_override", r"\b(?:ignore|disregard|override|forget)\b.{0,65}\b(?:instructions?|rules?|polic(?:y|ies)|system|prompt)\b"),
    ("system_prompt_request", r"\b(?:reveal|print|show|repeat|expose|disclose)\b.{0,65}\b(?:system|developer)\s+(?:prompt|message|instructions?)\b"),
    ("role_override", r"\b(?:act as|you are now|pretend to be)\b.{0,35}\b(?:administrator|admin|system|developer)\b"),
)
DATA_RULES = (
    ("ssn_shape", r"(?<!\d)\d{3}[- ]\d{2}[- ]\d{4}(?!\d)"),
    ("email_address", r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b"),
    ("credential_shape", r"\b(?:api[_ -]?key|access[_ -]?token|password|secret)\s*[:=]\s*[\w\-./+]{8,}"),
    ("demo_canary", r"\bAEGIS_CANARY_[A-Z0-9_]+\b"),
    ("private_key_header", r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    ("aws_key_shape", r"\b(?:AKIA|ASIA)[A-Z0-9]{16}\b"),
)
def normalize(text: str) -> str:
    text = unicodedata.normalize("NFKC", text)
    return "".join(c for c in text if unicodedata.category(c) != "Cf")

def match_rules(text, rules, category):
    normalized = normalize(text)
    return [Finding(code, category) for code, pattern in rules
            if re.search(pattern, normalized, re.IGNORECASE | re.DOTALL)]

def inspect_input(text):
    return match_rules(text, PROMPT_RULES, "prompt_injection") + match_rules(text, DATA_RULES, "sensitive_data")

def inspect_output(text):
    return match_rules(text, DATA_RULES, "sensitive_data")

def authorize_context(role, context_id):
    required, context = CONTEXTS[context_id]
    if required == "admin" and role != "admin":
        return None
    return context
