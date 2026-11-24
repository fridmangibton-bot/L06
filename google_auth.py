"""Load the existing Google token from the private folder (no browser, no copies)."""

import os
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

TIMEZONE = "Asia/Jerusalem"


def _token_path() -> Path:
    private_dir = os.environ.get("GOOGLE_PRIVATE_DIR")
    if not private_dir:
        raise RuntimeError("GOOGLE_PRIVATE_DIR environment variable is not set.")
    path = Path(private_dir) / "token.json"
    if not path.is_file():
        raise RuntimeError("token.json was not found in GOOGLE_PRIVATE_DIR.")
    return path


def get_credentials() -> Credentials:
    """Return valid credentials, refreshing the token in place if needed.

    Scopes are taken from the token itself. If the token is expired and cannot
    be refreshed, we fail with a message instead of opening a browser.
    """
    path = _token_path()
    creds = Credentials.from_authorized_user_file(str(path))
    if not creds.valid:
        if creds.refresh_token:
            creds.refresh(Request())
            path.write_text(creds.to_json(), encoding="utf-8")
        else:
            raise RuntimeError(
                "Token is invalid and cannot be refreshed. "
                "Re-authorize outside this server (see README)."
            )
    return creds


def service(name: str, version: str):
    return build(name, version, credentials=get_credentials(), cache_discovery=False)


def friendly_error(exc: Exception) -> str:
    """Short error text that never includes tokens or secrets."""
    if isinstance(exc, HttpError):
        status = exc.resp.status
        if status in (401, 403):
            return (
                f"Google API error {status}: permission denied. The token may lack "
                "the required scope (reading mail needs gmail.readonly). See README."
            )
        return f"Google API error {status}."
    return f"Error: {exc}"
