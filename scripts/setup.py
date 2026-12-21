"""Create a local .env with random tokens without overwriting existing settings."""
from pathlib import Path
import secrets

path = Path(".env")
try:
    with path.open("x", encoding="utf-8") as f:
        f.write("AEGIS_BACKEND=mock\n")
        f.write("AEGIS_USER_TOKEN=" + secrets.token_urlsafe(32) + "\n")
        f.write("AEGIS_ADMIN_TOKEN=" + secrets.token_urlsafe(32) + "\n")
        f.write("AEGIS_MODEL=llama3.2:3b\n")
    try:
        path.chmod(0o600)
    except OSError:
        pass
    print("Created .env. Open it locally to retrieve the two tokens. Do not commit it.")
except FileExistsError:
    print(".env already exists; no changes made.")
