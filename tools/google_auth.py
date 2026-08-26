from __future__ import annotations

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow

from config import get_settings

SCOPES = [
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/gmail.send",
    "https://www.googleapis.com/auth/calendar.readonly",
    "https://www.googleapis.com/auth/calendar.events",
]


def get_google_credentials() -> Credentials:
    """Load cached Google OAuth credentials, refreshing or authorizing as needed."""
    settings = get_settings()
    creds: Credentials | None = None

    if settings.google_token_path.exists():
        creds = Credentials.from_authorized_user_file(str(settings.google_token_path), SCOPES)

    if creds and creds.valid:
        return creds

    if creds and creds.expired and creds.refresh_token:
        creds.refresh(Request())
    else:
        if not settings.google_credentials_path.exists():
            raise FileNotFoundError(
                "Google OAuth client file not found: "
                f"{settings.google_credentials_path}. Download it from Google Cloud Console "
                "(APIs & Services > Credentials) and set GOOGLE_CREDENTIALS_PATH if needed."
            )
        flow = InstalledAppFlow.from_client_secrets_file(str(settings.google_credentials_path), SCOPES)
        creds = flow.run_local_server(port=0)

    settings.google_token_path.parent.mkdir(parents=True, exist_ok=True)
    settings.google_token_path.write_text(creds.to_json(), encoding="utf-8")
    return creds
