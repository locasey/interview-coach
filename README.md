# Interview Coach

A Claude Code-based interview coach covering the full job search lifecycle — JD analysis, resume and LinkedIn optimization, storybank management, mock interviews, transcript analysis, and post-offer negotiation. 23 commands. Scores answers across five dimensions, diagnoses root causes, and adapts to your specific patterns across sessions.

Say `kickoff`, share your resume, and you're being coached in under 2 minutes.

---

## What It Does

**Scoring and diagnosis** — Answers scored on Substance, Structure, Relevance, Credibility, and Differentiation, calibrated to seniority. Scores map to root causes with targeted fixes.

**Adaptive coaching** — Decision tree triages your bottleneck after scoring and branches to the right drill. Different path for every candidate based on actual patterns.

**Multi-format transcript analysis** — Paste raw transcripts from Otter, Zoom, Grain, Teams, or any tool. Auto-detects format (behavioral, system design, panel, mixed) and adapts analysis accordingly.

**Storybank** — Full STAR stories with earned secrets, strength ratings, and rapid-retrieval drills. Story-to-question mapping with portfolio optimization resolves conflicts, tracks freshness, and finds the 2-3 narrative themes across your stories.

**Practice and mocks** — 8-stage drill progression plus full 4-6 question mock interviews in behavioral, system design, case study, panel, and technical+behavioral formats. Every round includes the interviewer's perspective.

**Outcome calibration** — Tracks whether practice scores predict real outcomes. After 3+ real interviews, runs scoring drift detection and recalibrates. Learns from successes too.

**Role-fit assessment** — Evaluates fit across five dimensions. Distinguishes strong fits from investable stretches so you focus energy where you're competitive.

**Company intelligence** — Three research depth levels with structured search protocol and claim verification. Every company-specific finding maps to a source tier.

**Interview intelligence** — Learns from real experience. Question patterns, what works for you specifically, feedback-outcome correlations — all from your actual interviews.

**Session continuity** — Persistent `coaching_state.md` tracks everything across sessions. Saves automatically after every major workflow.

**Challenge protocol (Level 5)** — At Directness Level 5: stories get red-teamed, progress includes a Hard Truth section, hype includes a pre-mortem, rejections get mined for leverage, avoidance patterns named directly. Levels 1-4 unaffected.

**Application materials** — Section-by-section LinkedIn and resume audits, core positioning statement with constraint variants, networking outreach coaching for 9 message types.

**JD decoding** — Six decoding lenses, confidence-labeled interpretations, fit assessment, batch triage for comparing multiple JDs.

**Job search pattern analysis** — The weekly job radar surfaces new postings automatically. `search-reflection` pauses to ask: What's resonating? What patterns are working? Evaluates discovered jobs across five dimensions (tangibility, mission alignment, stakeholder interface, seniority fit, tech stack) and recommends refinements to narrow the search.

**Comp coaching** — Pre-offer comp coaching with scripts; post-offer negotiation with exact language. Covers salary history deflection, range construction, and all negotiation levers.

**Differentiation** — Earned secrets and spiky POVs are first-class, not afterthoughts.

---

## Job Tracker (Automated)

Passive job market monitoring via GitHub Actions — **disabled by default for forked instances, but easy to enable if you want it.**

**How it works (when enabled):**
- Scanner runs **Mon + Thu at 8am ET** — searches for roles via Claude web search
- New finds become **GitHub Issues** with a structured template, labeled `discovered`
- **Weekly email digest** sent Mon at 9am ET: new roles this week + active pipeline status
- Drop a **LinkedIn URL or raw JD text** into the coach — it finds the canonical posting and creates a GitHub Issue automatically

**Pipeline stages (tracked as labels):** `discovered → decoded → researched → applied → screening → interviewing → closed`

**Coaching commands update issues automatically** — `decode`, `research`, `prep`, and outcome reports all sync to the corresponding GitHub Issue.

**Why disabled by default?**
Automations require external API keys (Serper for job search, Gmail for digests). For security and to avoid unexpected failures, they're turned off in forked instances. You can still:
- Run `python scripts/scanner.py` manually anytime (after setting up secrets)
- Trigger the workflows manually from the GitHub Actions tab
- Re-enable the schedule if you set up the secrets

**Optional Setup — Enable Automations:**

1. **Job Scanner** (searches for roles automatically):
   - Go to your repo's Settings → Secrets and variables → Actions
   - Click "New repository secret"
   - Add `SERPER_API_KEY` (get free key at [serper.dev](https://serper.dev))
   - Uncomment the `schedule` block in `.github/workflows/job_scanner.yml`
   - Scanner will run Mon + Thu at 8am ET starting next cycle

2. **GitHub CLI setup** (optional, enables auto-tagging of discovered jobs):
   1. Install: `winget install GitHub.cli` (Windows) or `brew install gh` (Mac)
   2. Authenticate: Run `gh auth login` in your terminal and follow the prompts
   3. Once authenticated, the coach can auto-tag issues (e.g., `strong-fit`, `weak-fit`) when analyzing discovered jobs via `search-reflection`

3. **Weekly Email Digest** (optional, sends summary Mon 9am ET):
   - Go to [developers.google.com/oauthplayground](https://developers.google.com/oauthplayground)
   - Click gear icon → check "Use your own OAuth credentials" → enter your Gmail OAuth credentials
   - Select scope: `https://www.googleapis.com/auth/gmail.send` → Authorize → Exchange code for tokens
   - Copy the Refresh token
   - Add `GMAIL_CLIENT_ID`, `GMAIL_CLIENT_SECRET`, `GMAIL_REFRESH_TOKEN`, `DIGEST_EMAIL_TO` to GitHub repo secrets
   - Uncomment the `schedule` block in `.github/workflows/weekly_email.yml`
   - Digest will send automatically next Monday

**Linear migration:** When ready, swap GitHub Issues → Linear MCP. Same logic, ~1 hour.

---

## Quick Start

### Option 1: Claude Code (recommended)

```bash
git clone https://github.com/noamseg/interview-coach-skill.git
cd interview-coach-skill
mv SKILL.md CLAUDE.md
```

Open in Claude Code and say `kickoff`. Requires any paid Claude plan.

### Option 2: OpenAI Codex

```bash
git clone https://github.com/noamseg/interview-coach-skill.git
cd interview-coach-skill
mv SKILL.md AGENTS.md
```

Open in Codex and say `kickoff`. Requires any paid ChatGPT plan.

---

The coach asks for your resume, target role, and timeline — then builds your profile and gives you a prioritized action plan. Everything saves to `coaching_state.md` automatically.

---

## Commands

### Getting Started
| Command | Purpose |
|---|---|
| `kickoff` | Setup profile, track, and preferences |

### Job Search Intelligence
| Command | Purpose |
|---|---|
| `search-reflection` | Analyze discovered jobs, extract patterns, refine search strategy (3 depth levels) |
| `decode` | JD analysis + batch triage (6 lenses, confidence-labeled) |
| `research [company]` | Company research + fit assessment (3 depth levels) |

### Interview Round Prep
| Command | Purpose |
|---|---|
| `prep [company]` | Role-specific prep brief with interviewer intelligence |
| `concerns` | Anticipate and counter likely interviewer concerns |
| `questions` | Generate tailored interviewer questions |
| `present` | Presentation round coaching (3 depth levels) |

### Application Materials
| Command | Purpose |
|---|---|
| `linkedin` | LinkedIn profile optimization (3 depth levels) |
| `resume` | Resume optimization — ATS, bullets, seniority, keywords (3 depth levels) |
| `pitch` | Core positioning statement + constraint variants |
| `outreach` | Networking outreach coaching — 9 message types (3 depth levels) |

### Pre-Interview
| Command | Purpose |
|---|---|
| `salary` | Early/mid-process comp coaching + scripts |
| `hype` | Pre-interview confidence + 3x3 plan. Level 5: includes pre-mortem |

### Practice and Simulation
| Command | Purpose |
|---|---|
| `practice` | Drill rounds with 8-stage progression |
| `mock [format]` | Full 4-6 question simulated interview |
| `stories` | Build/manage storybank + retrieval drills |

### Analysis, Tracking, Post-Interview
| Command | Purpose |
|---|---|
| `analyze` | Transcript analysis with format-aware parsing and triage |
| `debrief` | Post-interview rapid capture (same day) |
| `progress` | Trends, calibration, outcome tracking. Level 5: Hard Truth section |
| `feedback` | Capture recruiter feedback, outcomes, corrections, context |
| `thankyou` | Post-interview follow-up drafts |
| `negotiate` | Post-offer negotiation strategy + exact scripts |
| `reflect` | Post-search retrospective + archive |
| `help` | Context-aware command menu |

---

## Tracks

**Quick Prep** — For short timelines: research, prep brief, focused analysis, immediate actions.

**Full System** — For multi-week searches: storybank management, multi-format analysis, pattern tracking, calibration, mock simulations, 8-stage drill progression, outcome correlation, interview intelligence.

Choose during `kickoff`. Switch anytime.

---

## Repository Structure

```text
interview-coach-skill/
├── SKILL.md                        # Core skill — rename to CLAUDE.md to activate
├── README.md
├── coaching_state.md               # Created on first kickoff (auto-saved)
├── .github/
│   └── workflows/
│       ├── job_scanner.yml         # Runs Mon + Thu 8am ET — discovers new roles
│       └── weekly_email.yml        # Runs Mon 9am ET — sends pipeline digest
├── scripts/
│   ├── scanner.py                  # Claude web search → GitHub Issues
│   ├── email_digest.py             # Reads issues → Gmail digest
│   ├── get_gmail_token.py          # One-time OAuth token generator (run locally)
│   └── requirements.txt
└── references/
    ├── commands/                   # Per-command workflows (loaded on demand)
    │   ├── kickoff.md
    │   ├── research.md
    │   ├── prep.md
    │   ├── analyze.md
    │   ├── debrief.md
    │   ├── practice.md
    │   ├── mock.md
    │   ├── stories.md
    │   ├── search-reflection.md
    │   ├── concerns.md
    │   ├── questions.md
    │   ├── linkedin.md
    │   ├── resume.md
    │   ├── pitch.md
    │   ├── outreach.md
    │   ├── decode.md
    │   ├── present.md
    │   ├── salary.md
    │   ├── hype.md
    │   ├── thankyou.md
    │   ├── progress.md
    │   ├── negotiate.md
    │   ├── feedback.md
    │   ├── reflect.md
    │   └── help.md
    ├── cross-cutting.md            # Shared modules: gap-handling, signal-reading, differentiation
    ├── rubrics-detailed.md         # Scoring anchors, root causes, seniority calibration
    ├── role-drills.md              # Role-specific drills + interviewer archetypes
    ├── differentiation.md          # Earned secrets, spiky POVs
    ├── transcript-processing.md    # Format-aware transcript analysis guide
    ├── transcript-formats.md       # Format detection + normalization
    ├── storybank-guide.md          # Story management + retrieval
    ├── story-mapping-engine.md     # Portfolio-optimized story mapping
    ├── calibration-engine.md       # Scoring drift detection + recalibration
    ├── challenge-protocol.md       # Five-lens challenge framework (Level 5)
    └── examples.md                 # Worked examples: scored answers, rewrites, triage
```

---

## Best Results

1. Share a real resume — not a summary.
2. Run `search-reflection` after the first weekly job digest (end of week 1) — catches patterns early and refines your radar.
3. Include a full JD for `prep`, and the interview format if you know it.
4. Use real transcripts for `analyze`. More input = sharper triage.
5. Keep a living storybank with `stories`. Extract earned secrets for every story.
6. Run `progress` weekly — tracks self-assessment accuracy, not just scores.
7. Log real outcomes after interviews. The system correlates practice with results.
8. Run `feedback` when you hear from a recruiter — good or bad.
9. Run `mock` before important interviews. Drills build skills; mocks test the full arc.
10. Run `debrief` same day as a real interview — signals fade fast.
11. Run `decode` before applying — assess fit and decide if the role is worth your time.
12. Run `salary` before your first recruiter call — that's the highest-leverage comp moment.

---

## FAQ

**How is this different from asking ChatGPT for interview help?**
Generic LLM advice gives you the same output regardless of your patterns. This system scores you, tracks scores over time, diagnoses root causes, builds a storybank, and adapts based on what the data reveals. It remembers previous sessions and changes its approach when something isn't working.

**Does this only work for tech roles?**
No. Core workflows are role-agnostic. Role drills include PM, Engineering, Design, Data Science, Research, Operations, and Marketing.

**Why is the feedback direct?**
Set your directness level (1-5) during kickoff. At Level 5 the Challenge Protocol activates. Levels 1-4 are gentler — same rigor, softer delivery. The scores never change based on directness setting.

**How does it work across sessions?**
`coaching_state.md` tracks storybank, scores, patterns, drill progression, interview outcomes, and interview loops. Read at session start, saved automatically after every major workflow.

---

## Contributing

Open an issue or PR with repro steps, current behavior, expected behavior, and optional fix.

---

## Public Version Sync

This repo is **private** and contains personal coaching history. A public template version exists at [locasey/interview-coach](https://github.com/locasey/interview-coach) for friends and family to use without exposing personal data.

**When shipping updates to interview-coach-skill, remember to sync changes to the public repo:**
- Core command logic, workflows, and rubrics
- Bug fixes and improvements  
- New features and schema changes
- Documentation and reference materials

Use a descriptive commit message on the public repo: `Sync from interview-coach-skill: [feature/fix]`. This keeps both repos current and consistent.

---

## Credits

Created by [Noam Segal](https://www.linkedin.com/in/noamsegal/).

---

## License

MIT
