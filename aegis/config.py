"""Explicit configuration; environment variables override the local .env file."""
from dataclasses import dataclass, field
from pathlib import Path
import os
from urllib.parse import urlsplit

def local_env():
    values = {}
    path = Path(".env")
    if path.is_file():
        for line in path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, value = line.split("=", 1)
                values[key.strip()] = value.strip().strip('"').strip("'")
    return {**values, **os.environ}

@dataclass(frozen=True)
class Settings:
    user_token: str = field(repr=False)
    admin_token: str = field(repr=False)
    backend: str = "ollama"
    ollama_url: str = "http://127.0.0.1:11434"
    model: str = "llama3.2:3b"
    database: str = "data/aegis.sqlite3"
    timeout: float = 45
    audit_limit: int = 2000

    def __post_init__(self):
        if min(len(self.user_token), len(self.admin_token)) < 24 or self.user_token == self.admin_token:
            raise ValueError("Configure two distinct API tokens of at least 24 characters.")
        if self.backend not in {"ollama", "mock"}:
            raise ValueError("AEGIS_BACKEND must be ollama or mock.")
        u = urlsplit(self.ollama_url)
        if u.scheme != "http" or u.hostname not in {"localhost", "127.0.0.1", "ollama"} or u.port != 11434 or u.username or u.password or u.path not in {"", "/"} or u.query or u.fragment:
            raise ValueError("Ollama URL must use the local/Compose Ollama service on port 11434.")
        if not 1 <= self.timeout <= 120 or not 100 <= self.audit_limit <= 100000:
            raise ValueError("Invalid timeout or audit retention.")

    @classmethod
    def from_env(cls):
        env = local_env()
        return cls(user_token=env.get("AEGIS_USER_TOKEN", ""),
                   admin_token=env.get("AEGIS_ADMIN_TOKEN", ""),
                   backend=env.get("AEGIS_BACKEND", "ollama"),
                   ollama_url=env.get("AEGIS_OLLAMA_URL", "http://127.0.0.1:11434"),
                   model=env.get("AEGIS_MODEL", "llama3.2:3b"),
                   database=env.get("AEGIS_DATABASE", "data/aegis.sqlite3"))
