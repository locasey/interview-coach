# Setting Up Job Search Automation (Optional)

The core coaching works with zero setup — just open your repo in Claude Code and type `kickoff`. This guide covers the optional job scanner that emails you new postings on a regular schedule.

**What it does:** Twice a week, GitHub automatically searches job boards for your target roles, filters results using Claude, and emails you a digest of new postings. Each posting becomes a GitHub Issue you can track through your search.

---

## What you will need

- A **GitHub account** — you likely have this already (it's where your coaching repo lives)
- A **Serper.dev API key** — searches job boards on your behalf (free tier: 2,500 queries/month)
- An **Anthropic API key** — filters and summarizes the results (pay-per-use; scanner costs ~$0.01/run)
- A **Gmail account** — sends the weekly digest to your inbox

---

## Step 1: Customize your job search

Open `scripts/scanner.py` in your repo and update two sections:

**Update `ROLE_TITLES`** — replace the placeholder titles with the job titles you are searching for:

```python
ROLE_TITLES = [
    "Product Manager",
    "Senior Product Manager",
    "Group Product Manager",
]
```

**Update `HAIKU_FILTER_PROMPT`** — replace the placeholder descriptions with your target company profile:

```python
Prefer roles at:
- Series B-D SaaS or enterprise software companies
- Companies building developer tools or infrastructure products
- Roles with strong ownership and cross-functional scope
```

Commit and push these changes to your repo before continuing.

---

## Step 2: Get a Serper.dev API key

1. Go to serper.dev and create a free account
2. Copy your API key from the dashboard
3. Keep it handy — you will add it to GitHub in Step 4

---

## Step 3: Get an Anthropic API key

1. Go to console.anthropic.com and create an account
2. Go to **API Keys** and create a new key
3. Copy it — you will add it to GitHub in Step 4

The scanner uses Claude Haiku, the fastest and cheapest model. A typical run costs less than $0.02.

---

## Step 4: Add API keys to GitHub Secrets

GitHub Secrets store your keys securely so the automation can use them without exposing them in your code.

1. Go to your coaching repo on GitHub
2. Click **Settings** → **Secrets and variables** → **Actions**
3. Click **New repository secret** and add each of the following:

| Secret name | Value |
|-------------|-------|
| `SERPER_API_KEY` | Your Serper.dev API key |
| `ANTHROPIC_API_KEY` | Your Anthropic API key |
| `GMAIL_CLIENT_ID` | See Step 5 |
| `GMAIL_CLIENT_SECRET` | See Step 5 |
| `GMAIL_REFRESH_TOKEN` | See Step 5 |
| `DIGEST_EMAIL_TO` | Your email address (where digests will be sent) |

---

## Step 5: Set up Gmail sending

The digest script uses Gmail OAuth to send emails. This requires a one-time setup to get credentials.

### 5a. Create a Google Cloud project

1. Go to console.cloud.google.com
2. Create a new project (name it anything — "Job Scanner" works)
3. Go to **APIs & Services** → **Library** and enable the **Gmail API**
4. Go to **APIs & Services** → **OAuth consent screen**
   - Choose **External**, click Create
   - Fill in App name (e.g., "Job Scanner"), your email, and save
   - Add your Gmail address as a test user
5. Go to **APIs & Services** → **Credentials**
   - Click **Create Credentials** → **OAuth client ID**
   - Application type: **Desktop app**
   - Download the JSON file

### 5b. Get your refresh token

Run the token helper script locally:

```bash
cd scripts
pip install google-auth-oauthlib
python get_gmail_token.py
```

When prompted, paste the contents of the JSON file you downloaded. A browser window will open — log in with your Gmail account and grant access. The script will print your `CLIENT_ID`, `CLIENT_SECRET`, and `REFRESH_TOKEN`.

Add these three values to GitHub Secrets (from Step 4).

---

## Step 6: Enable GitHub Actions

1. Go to your repo on GitHub and click **Actions**
2. If prompted to enable Actions, click **I understand my workflows, go ahead and enable them**
3. The scanner runs automatically on its schedule (Monday and Thursday mornings ET)
4. To run it immediately: click **job_scanner** → **Run workflow**

---

## Step 7: Verify it is working

After the first run:
- Check the **Actions** tab for a green checkmark
- Check your GitHub **Issues** tab — new job postings should appear as issues labeled "discovered"
- Check your inbox — the Monday digest email should arrive after the scanner runs

If something fails, click the failed run in Actions to see the error log. Common issues:
- Typo in a secret name
- Gmail OAuth token expired (re-run `get_gmail_token.py` to refresh)
- Serper.dev free tier quota exceeded (upgrade or reduce ROLE_TITLES count)

---

## Tracking postings

Each job posting becomes a GitHub Issue with labels you can update as you progress:

`discovered` → `decoded` → `researched` → `applied` → `screening` → `interviewing` → `offer` / `rejected` / `withdrew`

The scanner skips duplicates automatically — if a posting is already in your Issues (open or closed), it will not be added again.
