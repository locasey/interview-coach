"""
Weekly Email Digest — reads GitHub Issues and sends a formatted email summary.

Runs every Monday at 9am ET via GitHub Actions (after the scanner).
Skips send if there are zero new discoveries and an empty pipeline.

Required env vars:
  GITHUB_TOKEN        — auto-provided by GitHub Actions
  GITHUB_REPO         — e.g. "locasey/interview-coach-skill"
  GMAIL_CLIENT_ID     — Google Cloud Console
  GMAIL_CLIENT_SECRET — Google Cloud Console
  GMAIL_REFRESH_TOKEN — from get_gmail_token.py
  DIGEST_EMAIL_TO     — recipient address
"""

import os
import re
import base64
from datetime import datetime, timedelta, timezone
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from github import Github
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

FIT_COLORS = {
    "strong-fit": "#1a7f37",
    "investable-stretch": "#0550ae",
    "long-shot-stretch": "#9a6700",
    "weak-fit": "#6e7781",
    "not-interested": "#6e7781",
}
FIT_DISPLAY = {
    "strong-fit": "Strong Fit",
    "investable-stretch": "Investable Stretch",
    "long-shot-stretch": "Long-Shot Stretch",
    "weak-fit": "Weak Fit",
    "not-interested": "Not Interested",
}

# Labels that indicate a fit verdict has been assigned
FIT_VERDICT_LABELS = {"strong-fit", "investable-stretch", "long-shot-stretch", "weak-fit", "not-interested"}

# Labels that remove a role from the email entirely
EXCLUDE_FROM_EMAIL = {"weak-fit", "not-interested", "long-shot-stretch"}

# Labels used to build the Watching section
WATCHING_LABELS = {"decoded", "researched"}

# Labels used to build the Active Pipeline section
ACTIVE_LABELS = {"applied", "screening", "interviewing"}
ACTIVE_DISPLAY = {"applied": "Applied", "screening": "Screening", "interviewing": "Interviewing"}


def get_gmail_service():
    creds = Credentials(
        token=None,
        refresh_token=os.environ["GMAIL_REFRESH_TOKEN"],
        token_uri="https://oauth2.googleapis.com/token",
        client_id=os.environ["GMAIL_CLIENT_ID"],
        client_secret=os.environ["GMAIL_CLIENT_SECRET"],
        scopes=["https://www.googleapis.com/auth/gmail.send"],
    )
    return build("gmail", "v1", credentials=creds)


def parse_issue_body(body):
    fields = {}
    for field in ["Role", "Company", "Source", "Fit Verdict"]:
        match = re.search(rf"\*\*{field}:\*\*\s*(.+)", body or "")
        fields[field.lower().replace(" ", "_")] = match.group(1).strip() if match else "N/A"
    return fields


def get_label_names(issue):
    return {label.name for label in issue.labels}


def get_fit_verdict_label(issue):
    """Return the fit verdict label name, or None if none assigned."""
    names = get_label_names(issue)
    for label in FIT_VERDICT_LABELS:
        if label in names:
            return label
    return None


def get_active_label(issue):
    """Return the active pipeline stage label, or None."""
    names = get_label_names(issue)
    for label in ACTIVE_LABELS:
        if label in names:
            return label
    return None


def fit_badge(verdict_label):
    """Return an HTML color-coded badge for a fit verdict label."""
    if verdict_label is None:
        return '<span style="color:#6e7781;font-size:13px;">Pending</span>'
    color = FIT_COLORS.get(verdict_label, "#6e7781")
    display = FIT_DISPLAY.get(verdict_label, verdict_label.replace("-", " ").title())
    return f'<span style="color:{color};font-size:13px;">{display}</span>'


def build_html(active_issues, watching_issues, new_issues, week_str):
    # Active Pipeline section
    rows_active = ""
    for issue in active_issues:
        f = parse_issue_body(issue.body)
        stage_label = get_active_label(issue)
        stage = ACTIVE_DISPLAY.get(stage_label, "Active")
        verdict_label = get_fit_verdict_label(issue)
        days_ago = (datetime.now(timezone.utc) - issue.created_at).days
        rows_active += f"""
        <tr>
          <td style="padding:8px 0;border-bottom:1px solid #eee;">
            <strong>{f['company']}</strong> &middot; {f['role']}<br>
            <span style="font-size:13px;color:#57606a;">{stage}</span>
            &nbsp;&middot;&nbsp; {fit_badge(verdict_label)}
            &nbsp;&middot;&nbsp;
            <span style="font-size:12px;color:#57606a;">{days_ago}d in pipeline</span><br>
            <a href="{issue.html_url}" style="font-size:12px;color:#0550ae;">View issue</a>
          </td>
        </tr>"""

    # Watching section
    rows_watching = ""
    for issue in watching_issues:
        f = parse_issue_body(issue.body)
        verdict_label = get_fit_verdict_label(issue)
        label_names = get_label_names(issue)
        next_action = "Ready for prep" if "decoded" in label_names else "Ready for decode"
        rows_watching += f"""
        <tr>
          <td style="padding:8px 0;border-bottom:1px solid #eee;">
            <strong>{f['company']}</strong> &middot; {f['role']}<br>
            {fit_badge(verdict_label)}
            &nbsp;&middot;&nbsp;
            <span style="font-size:12px;color:#57606a;">{next_action}</span><br>
            <a href="{issue.html_url}" style="font-size:12px;color:#0550ae;">View issue</a>
          </td>
        </tr>"""

    # New This Week section
    rows_new = ""
    for issue in new_issues:
        f = parse_issue_body(issue.body)
        verdict_label = get_fit_verdict_label(issue)
        source_link = (
            f'<a href="{f["source"]}" style="font-size:12px;color:#0550ae;">View posting</a>'
            if f["source"] != "N/A"
            else ""
        )
        rows_new += f"""
        <tr>
          <td style="padding:8px 0;border-bottom:1px solid #eee;">
            <strong>{f['company']}</strong> &middot; {f['role']}<br>
            {fit_badge(verdict_label)}
            {f'&nbsp;&middot;&nbsp; {source_link}' if source_link else ''}
            &nbsp;&middot;&nbsp;
            <a href="{issue.html_url}" style="font-size:12px;color:#0550ae;">View issue</a>
          </td>
        </tr>"""

    active_section = f"""
    <h3 style="margin:0 0 8px;font-size:15px;color:#24292f;">
      Active Pipeline ({len(active_issues)})
    </h3>
    <table width="100%" cellpadding="0" cellspacing="0">{rows_active}</table>
    """ if active_issues else ""

    watching_section = f"""
    <h3 style="margin:24px 0 8px;font-size:15px;color:#24292f;">
      Watching ({len(watching_issues)})
    </h3>
    <table width="100%" cellpadding="0" cellspacing="0">{rows_watching}</table>
    """ if watching_issues else ""

    new_section = f"""
    <h3 style="margin:24px 0 8px;font-size:15px;color:#24292f;">
      New This Week ({len(new_issues)})
    </h3>
    <table width="100%" cellpadding="0" cellspacing="0">{rows_new}</table>
    """ if new_issues else ""

    return f"""
    <html><body style="font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;
      max-width:600px;margin:0 auto;padding:24px;color:#24292f;">
      <h2 style="margin:0 0 4px;font-size:18px;">Job Radar &middot; {week_str}</h2>
      <hr style="border:none;border-top:1px solid #eee;margin:12px 0 20px;">
      {active_section}
      {watching_section}
      {new_section}
      <hr style="border:none;border-top:1px solid #eee;margin:24px 0 12px;">
      <p style="font-size:12px;color:#57606a;margin:0;">
        Drop a job URL or paste a JD into your coach to track it. Run <code>triage</code> to quickly assign fit verdicts.
      </p>
    </body></html>
    """


def build_subject(active_count, new_count, week_str):
    parts = []
    if active_count:
        parts.append(f"{active_count} in pipeline")
    if new_count:
        parts.append(f"{new_count} new role{'s' if new_count != 1 else ''}")
    signal = ", ".join(parts) if parts else "no activity"
    return f"Job Radar · {signal} · {week_str}"


def send_email(service, to, subject, html):
    msg = MIMEMultipart("alternative")
    msg["To"] = to
    msg["From"] = "me"
    msg["Subject"] = subject
    msg.attach(MIMEText(html, "html"))
    raw = base64.urlsafe_b64encode(msg.as_bytes()).decode()
    service.users().messages().send(userId="me", body={"raw": raw}).execute()
    print(f"Email sent to {to}")


def main():
    gh = Github(os.environ["GITHUB_TOKEN"])
    repo = gh.get_repo(os.environ["GITHUB_REPO"])

    one_week_ago = datetime.now(timezone.utc) - timedelta(days=7)
    week_str = datetime.now(timezone.utc).strftime("Week of %b %d, %Y")

    all_open = list(repo.get_issues(state="open"))

    # Active Pipeline: any open issue with an active-stage label
    active_issues = [
        i for i in all_open
        if get_active_label(i) is not None
    ]

    # Watching: strong-fit or investable-stretch + decoded or researched, not yet in active pipeline
    watching_issues = [
        i for i in all_open
        if get_fit_verdict_label(i) in {"strong-fit", "investable-stretch"}
        and get_label_names(i) & WATCHING_LABELS
        and get_active_label(i) is None
    ]

    # New This Week: discovered in last 7 days, excluding noisy verdicts
    new_issues = [
        i for i in all_open
        if any(l.name == "discovered" for l in i.labels)
        and i.created_at >= one_week_ago
        and not (get_label_names(i) & EXCLUDE_FROM_EMAIL)
    ]

    if not active_issues and not watching_issues and not new_issues:
        print("Nothing to report — skipping email.")
        return

    html = build_html(active_issues, watching_issues, new_issues, week_str)
    subject = build_subject(len(active_issues), len(new_issues), week_str)
    service = get_gmail_service()
    send_email(
        service,
        to=os.environ["DIGEST_EMAIL_TO"],
        subject=subject,
        html=html,
    )


if __name__ == "__main__":
    main()
