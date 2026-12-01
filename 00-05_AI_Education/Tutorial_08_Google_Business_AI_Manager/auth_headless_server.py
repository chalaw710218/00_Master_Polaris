import os
import sys
from google_auth_oauthlib.flow import InstalledAppFlow

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)
    except Exception:
        pass

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
CLIENT_SECRET_FILE = os.path.join(CURRENT_DIR, "client_secret.json")
TOKEN_FILE = os.path.join(CURRENT_DIR, "token.json")

SCOPES = [
    "https://www.googleapis.com/auth/business.manage"
]

def main():
    print("STARTING_AUTH_SERVER", flush=True)
    flow = InstalledAppFlow.from_client_secrets_file(CLIENT_SECRET_FILE, SCOPES)
    creds = flow.run_local_server(
        port=0,
        open_browser=False,
        prompt="consent",
        access_type="offline"
    )
    with open(TOKEN_FILE, "w", encoding="utf-8") as token:
        token.write(creds.to_json())
    print(f"AUTH_SUCCESS: saved to {TOKEN_FILE}", flush=True)

if __name__ == "__main__":
    main()
