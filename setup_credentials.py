"""
Quick setup script for Biology Study Search.
Run this to generate your credentials.json file.

You need your Google OAuth Client ID and Client Secret from:
https://console.cloud.google.com/auth/clients
"""

import json
import sys


def main():
    print("=" * 55)
    print("  Biology Study Search - Credentials Setup")
    print("=" * 55)
    print()
    print("You need your OAuth Client ID and Client Secret from")
    print("Google Cloud Console > Google Auth Platform > Clients")
    print()

    client_id = input("Paste your Client ID: ").strip()
    if not client_id:
        print("Error: Client ID is required.")
        sys.exit(1)

    client_secret = input("Paste your Client Secret: ").strip()
    if not client_secret:
        print("Error: Client Secret is required.")
        sys.exit(1)

    credentials = {
        "web": {
            "client_id": client_id,
            "client_secret": client_secret,
            "auth_uri": "https://accounts.google.com/o/oauth2/auth",
            "token_uri": "https://oauth2.googleapis.com/token",
            "auth_provider_x509_cert_url": "https://www.googleapis.com/oauth2/v1/certs",
            "redirect_uris": ["http://localhost:5000/oauth2callback"],
        }
    }

    with open("credentials.json", "w") as f:
        json.dump(credentials, f, indent=2)

    print()
    print("credentials.json created successfully!")
    print()
    print("Now run:  python app.py")
    print("Then open: http://localhost:5000")


if __name__ == "__main__":
    main()
