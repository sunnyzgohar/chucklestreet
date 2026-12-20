"""One-time YouTube sign-in for the Chuckle Street channel. Runs on the owner's PC (it only opens a browser and waits
for the click; nothing heavy), once - and again only if the sign-in is ever revoked.

A browser window opens: choose the CHUCKLE STREET channel, then Allow. It uses the OAuth client of the owner's own
Google Cloud project "grandma-pipeline" (the Grandma and Kakarotz channels already publish through it), saves the
sign-in key to ~/.config/chucklestreet/youtube_token.json and prints only the channel's name, to confirm.
The key is a secret: never print it, never commit it. GitHub gets it as the repository secret YOUTUBE_TOKEN
(gh secret set YOUTUBE_TOKEN -R sunnyzgohar/chucklestreet < that file).
"""
import sys
from pathlib import Path

CLIENT_SECRET = Path.home() / ".config" / "grandma-pipeline" / "client_secret.json"
TOKEN = Path.home() / ".config" / "chucklestreet" / "youtube_token.json"
SCOPES = ["https://www.googleapis.com/auth/youtube.upload", "https://www.googleapis.com/auth/youtube"]


def main():
    from google_auth_oauthlib.flow import InstalledAppFlow
    from googleapiclient.discovery import build

    flow = InstalledAppFlow.from_client_secrets_file(str(CLIENT_SECRET), SCOPES)
    creds = flow.run_local_server(
        port=0, open_browser=True, prompt="select_account consent",
        authorization_prompt_message="A browser window is opening: choose the CHUCKLE STREET channel, then Allow.",
        success_message="Done - Chuckle Street is connected. You can close this tab.")
    TOKEN.parent.mkdir(parents=True, exist_ok=True)
    TOKEN.write_text(creds.to_json(), encoding="utf-8")

    yt = build("youtube", "v3", credentials=creds, cache_discovery=False)
    names = [c["snippet"]["title"] for c in yt.channels().list(part="snippet", mine=True).execute().get("items", [])]
    print("signed in to channel:", ", ".join(names) or "(none)")
    if not any("chuckle" in n.lower() for n in names):
        print("NOT the Chuckle Street channel - run this again and pick Chuckle Street in the browser.")
        sys.exit(1)
    print("sign-in key saved (not shown):", TOKEN)


if __name__ == "__main__":
    main()
