"""One-time authorization helper (opens a browser; run it yourself, not via the MCP server).

Reads the client secret from GOOGLE_PRIVATE_DIR (default C:\\my-private) and
replaces token.json in that same folder. Never prints secrets or token contents.

Usage:
    uv run authorize.py
"""

import os
import sys
from pathlib import Path

from google_auth_oauthlib.flow import InstalledAppFlow

SCOPES = [
    "https://www.googleapis.com/auth/gmail.compose",
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/calendar.events",
]


def find_client_secret(folder: Path) -> Path:
    for name in ("credentials.json", "client_secret.json"):
        if (folder / name).is_file():
            return folder / name
    matches = sorted(folder.glob("client_secret*.json"))
    if matches:
        return matches[0]
    sys.exit(f"ERROR: no client secret file found in {folder}")


def main() -> None:
    folder = Path(os.environ.get("GOOGLE_PRIVATE_DIR", r"C:\my-private"))
    if not folder.is_dir():
        sys.exit(f"ERROR: folder not found: {folder}")

    flow = InstalledAppFlow.from_client_secrets_file(str(find_client_secret(folder)), SCOPES)
    creds = flow.run_local_server(port=0, open_browser=True)

    # Write to a temp file first, then replace, so a failure never leaves a broken token.
    token_path = folder / "token.json"
    tmp_path = folder / "token.json.tmp"
    tmp_path.write_text(creds.to_json(), encoding="utf-8")
    os.replace(tmp_path, token_path)
    print(f"New token.json saved in {folder} with scopes: gmail.compose, gmail.readonly, calendar.events")


if __name__ == "__main__":
    main()
