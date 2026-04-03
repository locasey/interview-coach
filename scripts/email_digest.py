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
    "strong": "#1a7f37",
    "investable stretch": "#0550ae",
    "long-shot stretch": "#9a6700",
    "weak": "#6e7781",
    "pending": "#6e7781",
}

PIPELINE_LABELS = {"decoded", "researched", "applied", "screening", "interviewing"}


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


def fit_color(verdict):
    key = verdict.lower()
    for k, v in FIT_COLORS.items():
        if k in key:
            return v
    return FIT_COLORS["pending"]


def build_html(new_issues, pipeline_issues, week_str):
    rows_new = ""
    for issue in new_issues:
        f = parse_issue_body(issue.body)
        color = fit_color(f["fit_verdict"])
        rows_new += f"""
        <tr>
          <td style="padding:8px 0;border-bottom:1px solid #eee;">
            <strong>{f['company']}</strong> &middot; {f['role']}<br>
            <span style="color:{color};font-size:13px;">{f['fit_verdict']}</span><br>
            <a href="{f['source']}" style="font-size:12px;color:#0550ae;">View posting</a>
            &nbsp;&middot;&nbsp;
            <a href="{issue.html_url}" style="font-size:12px;color:#0550ae;">View issue</a>
          </td>
        </tr>"""

    rows_pipeline = ""
    for issue in pipeline_issues:
        f = parse_issue_body(issue.body)
        label_names = [l.name for l in issue.labels if l.name in PIPELINE_LABELS]
        stage = label_names[0].title() if label_names else "Active"
        days_ago = (datetime.now(timezone.utc) - issue.created_at).days
        rows_pipeline += f"""
        <tr>
          <td style="padding:8px 0;border-bottom:1px solid #eee;">
            <strong>{f['company']}</strong> &middot; {f['role']}<br>
            <span style="font-size:13px;color:#57606a;">{stage} &mdash; added {days_ago}d ago</span>
            &nbsp;&middot;&nbsp;
            <a href="{issue.html_url}" style="font-size:12px;color:#0550ae;">View issue</a>
          </td>
        </tr>"""

    new_section = f"""
    <h3 style="margin:0 0 8px;font-size:15px;color:#24292f;">
      New This Week ({len(new_issues)})
    </h3>
    <table width="100%" cellpadding="0" cellspacing="0">{rows_new}</table>
    """ if new_issues else ""

    pipeline_section = f"""
    <h3 style="margin:24px 0 8px;font-size:15px;color:#24292f;">
      In Your Pipeline ({len(pipeline_issues)})
    </h3>
    <table width="100%" cellpadding="0" cellspacing="0">{rows_pipeline}</table>
    """ if pipeline_issues else ""

    return f"""
    <html><body style="font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;
      max-width:600px;margin:0 auto;padding:24px;color:#24292f;">
      <h2 style="margin:0 0 4px;font-size:18px;">Job Radar &middot; {week_str}</h2>
      <hr style="border:none;border-top:1px solid #eee;margin:12px 0 20px;">
      {new_section}
      {pipeline_section}
      <hr style="border:none;border-top:1px solid #eee;margin:24px 0 12px;">
      <p style="font-size:12px;color:#57606a;margin:0;">
        Drop a job URL or paste a JD into your coach to track it.
      </p>
    </body></html>
    """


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
    week_str = f"Week of {datetime.now().strftime('%b %d, %Y')}"

    all_open = list(repo.get_issues(state="open"))

    new_issues = [
        i for i in all_open
        if any(l.name == "discovered" for l in i.labels)
        and i.created_at >= one_week_ago
    ]

    pipeline_issues = [
        i for i in all_open
        if any(l.name in PIPELINE_LABELS for l in i.labels)
    ]

    if not new_issues and not pipeline_issues:
        print("Nothing to report — skipping email.")
        return

    html = build_html(new_issues, pipeline_issues, week_str)
    service = get_gmail_service()
    send_email(
        service,
        to=os.environ["DIGEST_EMAIL_TO"],
        subject=f"Job Radar · {week_str}",
        html=html,
    )


if __name__ == "__main__":
    main()
