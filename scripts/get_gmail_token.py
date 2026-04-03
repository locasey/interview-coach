"""
One-time script to generate Gmail OAuth refresh token.

Run this LOCALLY (not in GitHub Actions) to get your refresh token.
Then add the output values as GitHub repository secrets.

Usage:
  1. Create a project in Google Cloud Console
  2. Enable the Gmail API
  3. Create OAuth 2.0 credentials (Desktop app type)
  4. Download credentials.json to this directory
  5. Run: python scripts/get_gmail_token.py
  6. Copy the printed values to GitHub → Settings → Secrets and variables → Actions

Requires: google-auth-oauthlib (pip install google-auth-oauthlib)
"""

from google_auth_oauthlib.flow import Flow

SCOPES = ["https://www.googleapis.com/auth/gmail.send"]
REDIRECT_URI = "urn:ietf:wg:oauth:2.0:oob"


def main():
    flow = Flow.from_client_secrets_file(
        "credentials.json",
        scopes=SCOPES,
        redirect_uri=REDIRECT_URI,
    )
    auth_url, _ = flow.authorization_url(prompt="consent")
    print("\nOpen this URL in your browser:\n")
    print(auth_url)
    print("\nAfter approving, paste the code you receive here:")
    code = input("Code: ").strip()
    flow.fetch_token(code=code)
    creds = flow.credentials

    print("\n" + "="*60)
    print("Add these as GitHub repository secrets:")
    print("="*60)
    print(f"\nGMAIL_CLIENT_ID:\n{creds.client_id}")
    print(f"\nGMAIL_CLIENT_SECRET:\n{creds.client_secret}")
    print(f"\nGMAIL_REFRESH_TOKEN:\n{creds.refresh_token}")
    print("\nDIGEST_EMAIL_TO:\n<your email address>")
    print("="*60 + "\n")


if __name__ == "__main__":
    main()
