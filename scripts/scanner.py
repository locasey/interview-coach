"""
Job Scanner — searches for relevant job postings and creates GitHub Issues.

Runs 2x/week via GitHub Actions. Uses Serper.dev to search job boards and
Claude Haiku to filter/structure results, then creates GitHub Issues for
new postings in 'discovered' state.

Required env vars:
  SERPER_API_KEY     — serper.dev (free tier: 2,500 queries)
  ANTHROPIC_API_KEY  — Anthropic console
  GITHUB_TOKEN       — auto-provided by GitHub Actions
  GITHUB_REPO        — e.g. "locasey/interview-coach-skill"
"""

import os
import json
import re
import requests
from datetime import date
from pathlib import Path
from github import Github
import anthropic

# Load search config (with fallback to defaults if missing)
def load_config():
    config_path = Path(__file__).parent.parent / "search-config.json"
    if config_path.exists():
        with open(config_path, "r") as f:
            return json.load(f)
    return {
        "role_titles": [
            "Deployment Strategist",
            "Forward Deployed Engineer",
            "Implementation Manager",
            "Solutions Engineer",
        ],
        "positive_signals": [
            "Series B–D SaaS, government tech, regulated industry, or enterprise software companies",
            "Companies building data/analytics/AI products",
            "Roles involving customer-facing technical implementation or deployment",
        ],
        "negative_filters": [],
    }

CONFIG = load_config()
ROLE_TITLES = CONFIG["role_titles"]

# Scoped to ATS platforms that return clean, structured job postings
SERPER_QUERY_TEMPLATE = '"{role_title}" site:greenhouse.io OR site:lever.co OR site:ashbyhq.com'

def build_haiku_filter_prompt(role_title, results):
    """Build the Haiku filter prompt with dynamic positive/negative signals."""
    positive = "\n".join(f"- {sig}" for sig in CONFIG["positive_signals"])
    negative = ""
    if CONFIG["negative_filters"]:
        negative = "\n\nExclude roles at:\n"
        negative += "\n".join(f"- {filt}" for filt in CONFIG["negative_filters"])

    return f"""\
These are search results for "{role_title}" job postings. Identify which are real, \
currently-open job postings at actual companies (exclude: job aggregators, staffing agencies, \
expired listings, news articles, LinkedIn).

Prefer roles at:
{positive}{negative}

For each real posting, return a JSON object:
{{"company": "Company Name", "role": "Exact title from posting", "url": "direct link", \
"signals": ["why relevant — 2-3 bullets"], "notes": "one sentence on company type/stage"}}

Search results:
{results}

Return only a JSON array of matching postings. Empty array [] if none qualify.
"""

LABEL_COLORS = {
    "discovered": "0075ca",
    "decoded": "7057ff",
    "researched": "008672",
    "applied": "e4e669",
    "screening": "e99695",
    "interviewing": "d93f0b",
    "closed": "cfd3d7",
    "offer": "0e8a16",
    "rejected": "b60205",
    "withdrew": "f9d0c4",
    "strong-fit": "1a7f37",
    "investable-stretch": "0550ae",
    "long-shot-stretch": "9a6700",
    "weak-fit": "6e7781",
    "not-interested": "6e7781",
    "backlog": "e1e4e8",
}

ISSUE_TEMPLATE = """\
**Role:** {role}
**Company:** {company}
**Source:** {url}
**Date Found:** {date}
**Fit Verdict:** Pending
**Key Signals:**
{signals}
**Notes:** {notes}
"""


def ensure_labels(repo):
    existing = {label.name for label in repo.get_labels()}
    for name, color in LABEL_COLORS.items():
        if name not in existing:
            repo.create_label(name=name, color=color)
            print(f"Created label: {name}")


def get_existing_issues(repo):
    """Return (company+role keys, source URLs) for all issues across all states.

    Checking all states prevents re-discovery of closed issues (e.g. rejected
    companies or duplicate postings that were closed manually).
    URL match is the primary dedup key; company+role is the fallback.
    """
    existing_keys = set()
    existing_urls = set()
    for issue in repo.get_issues(state="all"):
        body = issue.body or ""
        company_match = re.search(r"\*\*Company:\*\*\s*(.+)", body)
        role_match = re.search(r"\*\*Role:\*\*\s*(.+)", body)
        url_match = re.search(r"\*\*Source:\*\*\s*(.+)", body)
        if company_match and role_match:
            existing_keys.add((
                company_match.group(1).strip().lower(),
                role_match.group(1).strip().lower(),
            ))
        if url_match:
            existing_urls.add(url_match.group(1).strip().lower())
    return existing_keys, existing_urls


def serper_search(role_title):
    """Fetch top 10 job posting results from Serper.dev."""
    query = SERPER_QUERY_TEMPLATE.format(role_title=role_title)
    response = requests.post(
        "https://google.serper.dev/search",
        headers={
            "X-API-KEY": os.environ["SERPER_API_KEY"],
            "Content-Type": "application/json",
        },
        json={"q": query, "num": 10},
        timeout=15,
    )
    response.raise_for_status()
    data = response.json()
    results = data.get("organic", [])
    print(f"  Serper returned {len(results)} results")
    return results


def haiku_filter(client, results, role_title):
    """Use Claude Haiku to identify real job postings from search snippets."""
    # Compact representation to minimise tokens
    snippets = "\n".join(
        f"{i+1}. {r.get('title', '')} | {r.get('link', '')} | {r.get('snippet', '')}"
        for i, r in enumerate(results)
    )
    prompt = build_haiku_filter_prompt(role_title, snippets)
    response = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=1024,
        messages=[{
            "role": "user",
            "content": prompt,
        }],
    )
    text = response.content[0].text.strip()
    # Strip markdown code fences if present
    text = re.sub(r'^```(?:json)?\s*', '', text, flags=re.MULTILINE)
    text = re.sub(r'\s*```$', '', text, flags=re.MULTILINE)
    match = re.search(r'\[.*\]', text, re.DOTALL)
    if not match:
        print(f"  No JSON array in Haiku response. Tail: {text[:200]}")
        return []
    try:
        postings = json.loads(match.group())
        print(f"  Haiku identified {len(postings)} postings")
        return postings
    except json.JSONDecodeError as e:
        print(f"  JSON parse error: {e}. Tail: {text[:200]}")
        return []


def search_jobs(client, role_title):
    """Search for job postings using Serper + Haiku filter."""
    print(f"Searching for: {role_title}")
    results = serper_search(role_title)
    if not results:
        return []
    return haiku_filter(client, results, role_title)


def create_issue(repo, job, existing_keys, existing_urls):
    url_key = job.get("url", "").strip().lower()
    company_key = job["company"].strip().lower()
    role_key = job["role"].strip().lower()

    if url_key and url_key in existing_urls:
        print(f"  Skipping duplicate (URL match): {job['company']} — {job['role']}")
        return False
    if (company_key, role_key) in existing_keys:
        print(f"  Skipping duplicate (company+role): {job['company']} — {job['role']}")
        return False

    signals = "\n".join(f"- {s}" for s in job.get("signals", []))
    body = ISSUE_TEMPLATE.format(
        role=job["role"],
        company=job["company"],
        url=job.get("url", "N/A"),
        date=date.today().isoformat(),
        signals=signals,
        notes=job.get("notes", ""),
    )

    issue = repo.create_issue(
        title=f"{job['company']} — {job['role']}",
        body=body,
        labels=["discovered"],
    )
    print(f"  Created issue #{issue.number}: {issue.title}")
    existing_keys.add((company_key, role_key))
    existing_urls.add(url_key)
    return True


def main():
    gh = Github(os.environ["GITHUB_TOKEN"])
    repo = gh.get_repo(os.environ["GITHUB_REPO"])
    client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])

    ensure_labels(repo)
    existing_keys, existing_urls = get_existing_issues(repo)
    print(f"Found {len(existing_keys)} existing tracked roles, {len(existing_urls)} known URLs")

    created = 0
    for role_title in ROLE_TITLES:
        jobs = search_jobs(client, role_title)
        print(f"  Found {len(jobs)} postings")
        for job in jobs:
            if create_issue(repo, job, existing_keys, existing_urls):
                created += 1

    print(f"\nDone. Created {created} new issue(s).")


if __name__ == "__main__":
    main()
