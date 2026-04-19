# Setup Guide — Interview Coach

## Quick Start (No Automations Needed)

1. **Clone the repo:**
   ```bash
   git clone https://github.com/locasey/interview-coach.git
   cd interview-coach
   ```

2. **Open in Claude Code:**
   ```bash
   mv SKILL.md CLAUDE.md
   code .
   ```

3. **Start coaching:**
   Type `kickoff` and follow the prompts. Everything works without any API keys or GitHub setup.

---

## Optional: Enable Job Search Automations

If you want the skill to automatically search for jobs and send you a weekly digest, follow these steps:

### Step 1: Get a Serper API Key (for job searches)

1. Go to [serper.dev](https://serper.dev)
2. Sign up (free tier includes enough searches)
3. Copy your API key

### Step 2: Add Secrets to Your GitHub Fork

1. Go to your forked repository on GitHub
2. Click **Settings** → **Secrets and variables** → **Actions**
3. Click **New repository secret**
4. Add these secrets:
   - `SERPER_API_KEY` (from Serper.dev)
   - `ANTHROPIC_API_KEY` (your Claude API key — optional, scanner uses web search by default)

### Step 3: Enable Job Scanner

1. In your repo, open `.github/workflows/job_scanner.yml`
2. Uncomment the `schedule` section (remove the `#` symbols):
   ```yaml
   on:
     schedule:
       - cron: '0 13 * * 1'  # Monday 8am ET
       - cron: '0 13 * * 4'  # Thursday 8am ET
     workflow_dispatch:
   ```
3. Commit and push
4. Scanner will run automatically Mon + Thu at 8am ET

**Manual trigger:** You can also run it anytime via the GitHub Actions tab → Job Scanner → Run workflow

### Step 4 (Optional): Enable Weekly Email Digest

1. Get Gmail OAuth credentials:
   - Go to [developers.google.com/oauthplayground](https://developers.google.com/oauthplayground)
   - Click the gear icon → check "Use your own OAuth credentials"
   - Go to [console.cloud.google.com](https://console.cloud.google.com) and create OAuth 2.0 credentials (if you don't have them)
   - Enter your Client ID and Secret in the playground
   - Select scope: `https://www.googleapis.com/auth/gmail.send`
   - Click Authorize and exchange code for tokens
   - Copy the Refresh token

2. Add to GitHub secrets:
   - `GMAIL_CLIENT_ID`
   - `GMAIL_CLIENT_SECRET`
   - `GMAIL_REFRESH_TOKEN`
   - `DIGEST_EMAIL_TO` (recipient email address)

3. Uncomment the `schedule` section in `.github/workflows/weekly_email.yml`

4. Commit and push — digest will send Mon at 9am ET

---

## Running Scripts Manually

### Job Scanner

Search for new roles anytime:
```bash
export SERPER_API_KEY="your-key-here"
export GITHUB_TOKEN="your-github-token"
python scripts/scanner.py
```

### Email Digest

Send the weekly digest manually:
```bash
export GITHUB_TOKEN="your-github-token"
export GMAIL_CLIENT_ID="your-client-id"
export GMAIL_CLIENT_SECRET="your-client-secret"
export GMAIL_REFRESH_TOKEN="your-refresh-token"
export DIGEST_EMAIL_TO="your-email@example.com"
python scripts/email_digest.py
```

---

## Troubleshooting

**"403 Forbidden" error from Serper:**
- Check that `SERPER_API_KEY` is set correctly in GitHub secrets
- Free tier has rate limits — if you hit them, wait 24 hours

**Email digest not sending:**
- Verify all Gmail secrets are correct (copy/paste exactly)
- Check that the recipient email is valid
- Refresh tokens expire after 6 months of inactivity — you may need to re-auth

**Unsure what to do:**
- All coaching works without automations. Just type `kickoff` to start.
- Automations are optional extras — you can ignore them entirely and still get full interview coaching.

---

## Disabling Automations Again

If automations are running and you want to turn them off:

1. Comment out the `schedule` sections in `.github/workflows/job_scanner.yml` and `.github/workflows/weekly_email.yml`
2. Or go to Settings → Actions → Disable all workflows
3. Manual triggers will still be available via the GitHub Actions tab if you ever want to run them

---

## Questions?

- Not a technical user? Just use the skill in Claude Code (`kickoff` command). Ignore all of this.
- Want to set up automations but stuck? Open an issue on GitHub.
- Found a bug? Report it on GitHub too.
