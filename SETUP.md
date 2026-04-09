# Biology Study Search - Setup Guide

## What's Already Done

- Google Cloud project **"biology-search"** created (ID: `biology-search-492714`)
- Google Drive API **enabled**
- OAuth consent screen **configured** (External, app name: Biology Search)
- OAuth Client **created** (Web application, redirect URI set)

## What You Still Need To Do

### Get Your Client Secret (1 minute)

Google no longer lets you download `credentials.json` directly. You need to get the **Client Secret** manually:

1. Go to: https://console.cloud.google.com/auth/clients?project=biology-search-492714
2. Click on the **Biology Search** client
3. Scroll down to **Client secrets**
4. Click **"Add secret"** to create a new one
5. **IMPORTANT**: Copy the secret value immediately when it appears (it's only shown once!)

### Option A: Run the Setup Script (Easiest)

```powershell
cd "C:\Users\miki\Desktop\New folder"
python setup_credentials.py
```

It will ask you to paste:
- **Client ID**: `83511255374-0u25ab7fu5p39sm9mj746vqpvk5p3lkf.apps.googleusercontent.com`
- **Client Secret**: (the secret you just copied)

### Option B: Use Environment Variables

```powershell
$env:GOOGLE_CLIENT_ID = "83511255374-0u25ab7fu5p39sm9mj746vqpvk5p3lkf.apps.googleusercontent.com"
$env:GOOGLE_CLIENT_SECRET = "your-secret-here"
python app.py
```

## Running the App

```powershell
cd "C:\Users\miki\Desktop\New folder"
python app.py
```

Open http://localhost:5000

### Optional: Enable AI Search

For smart AI-powered search (semantic matching, definitions, related terms):

```powershell
$env:ANTHROPIC_API_KEY = "sk-ant-your-key-here"
python app.py
```

## How to Use

1. **Connect** — Click "Connect Google Drive" to authenticate with Google
2. **Scan** — Click "Scan Drive" to index your biology documents and images
3. **Search** — Type any biology term and press Enter!

## Supported File Types

- **Documents**: Google Docs, PDF, Word (.docx), plain text
- **Images**: PNG, JPG, GIF, SVG, WebP

## Tips

- Name images descriptively (e.g., `mitosis-phases.png`, `cell-membrane-diagram.jpg`)
- Re-scan after adding new files to Drive
- The AI search finds related concepts even if the exact word isn't used
