# search-reflection — Discovered Jobs Pattern Analysis

### Purpose

The job radar (GitHub issue scanner + email digest) surfaces new postings weekly. But volume without analysis is noise. `search-reflection` pauses to ask: What's actually resonating? What patterns are we seeing? Are we finding the right roles, or are false positives wasting your time?

This command reviews discovered jobs against your fit lens and search strategy, extracts what's working and what isn't, and recommends refinements to narrow the radar.

### Core Concept

**Job fit isn't binary — it's dimensional:**
- **Tangibility**: Is the problem the candidate solves concrete (customer friction, operational impact) or abstract (infrastructure, platform building)?
- **Mission alignment**: Does the company/role mission align with your values (net positive, impact-driven, regulated space)?
- **Stakeholder interface**: Can you interface with customers/stakeholders, or is this pure engineering?
- **Seniority fit**: Does the role match your experience level, or are you overqualified / underqualified?
- **Tech stack alignment**: Do the technical requirements match your strength areas?

Each discovered job gets evaluated on these dimensions. Patterns emerge:
- "We're finding great SolEng roles but I'm underprepared for most of them" → refine by seniority, add SolEng bootcamp to prep strategy
- "FDE roles keep appearing but they're too low-level infra" → add negative filters (rule out developer tools, API infrastructure)
- "Peregrine-like roles are rare; most hits are random" → refine search keywords to emphasize govtech, regulated, data, customer-facing

### Priority Check

- If no jobs have been discovered yet: "The radar isn't returning results yet. Come back after the first weekly digest."
- If you haven't run `kickoff`: Soft gate — "I can assess fit, but without your full profile some judgments will be surface-level. Run `kickoff` first, or proceed with what we know?"

### Required Inputs

- At least one discovered job (pulled from GitHub issues with `discovered` label)

### Optional Inputs

- Depth level: Quick Review / Standard / Deep Analysis (default: Standard)
- Specific questions about a role or pattern

### Depth Levels

| Level | When to Use | What It Covers |
|---|---|---|
| **Quick Review** | Want a fast pulse on what's working | Show discovered jobs summary + one-line fit assessment per role + 1-2 pattern observations + next steps |
| **Standard** | Default. Comprehensive review. | All jobs shown + 5-dimensional fit assessment per role + pattern extraction (what's resonating, what's noise) + refined search keyword suggestions + strategy adjustment recommendations |
| **Deep Analysis** | High volume discovered (10+), or strategy pivot needed | All of Standard + competitor landscape (what other companies are hiring similar roles) + positioning fit (how your resume/pitch maps to recurring themes) + outreach opportunity identification + market timing signals |

### Fit Assessment Dimensions

For each discovered job, evaluate:

1. **Tangibility** (Does the problem the role solves feel real and concrete?)
   - Strong: Government/regulated space, specific customer problem, operational friction
   - Weak: Infrastructure/platform focus, generic "tech company," no clear customer impact
2. **Mission alignment** (Does the company mission resonate with you?)
   - Strong: Net positive, matches stated values (govtech, data, regulated)
   - Weak: Neutral/extractive, doesn't match your focus areas
3. **Stakeholder interface** (Can you interface with customers/external stakeholders?)
   - Strong: Customer-facing, requires external relationship management, client collaboration
   - Weak: Pure engineering, internal tooling, no customer contact
4. **Seniority fit** (Is this level appropriate for your experience?)
   - Strong: 2-4 years of relevant experience is typical for the role
   - Weak: Role requires 5+ years (overqualified/underqualified) or entry-level (overqualified)
5. **Tech stack alignment** (Do the tech requirements match your strengths?)
   - Strong: Python, full-stack, data engineering, AWS — your known territories
   - Weak: Unfamiliar stack with no learning motivation, or role emphasizes areas you don't want to develop

**Output format per job**: Role title | Company | Fit Verdict (Strong/Investable Stretch/Long-Shot Stretch/Weak) | Why

### Logic / Sequence (6 steps)

**Step 1: Load Discovered Jobs**
Query GitHub issues with `discovered` label. If none exist, say so and suggest waiting for the first digest. If most discovered issues already have fit verdict labels (from `triage`), surface those verdicts in the summary rather than treating everything as Pending — the pre-assigned verdicts become the starting point for pattern extraction in Step 4.

**Step 2: Display Summary**
Show all discovered jobs with company, role title, source link, and fit verdict (if assigned in the issue). Note: dates, number of jobs, any duplicate companies.

**Step 3: Dimensional Fit Assessment**
For each job, ask Liam: On the five dimensions above, where does this land? This is interactive — don't just score it yourself. Ask Liam one dimension at a time (Rule 1: one question at a time).
- "Looking at this [Role] at [Company] — it's solving [problem]. How tangible does that problem feel to you?"
- Based on response, move to next dimension.

**Step 4: Pattern Extraction**
After scoring all jobs, synthesize:
- **What's resonating**: Roles with 4-5 strong dimensions (these are signal). Common themes: govtech, regulated, data, customer-facing.
- **What's noise**: Roles with 2 or fewer strong dimensions. Common patterns: FDE/infrastructure, pure engineering, generic SaaS.
- **Seniority insight**: Are you underprepared for SolEng roles? Overshooting for early-stage?
- **Tech stack insight**: Are there skill gaps that keep appearing, or is the stack aligned?

**Step 5: Refined Search Strategy**
Based on patterns, recommend:
- **Positive keywords** to emphasize in the radar (govtech, government, regulated, customer success, deployment, strategy, etc.)
- **Negative keywords** to filter out (infra, API, platform, tool, developer, etc.)
- **Company types** to target (govtech, enterprise SaaS, regulated industry, public sector)
- **Role titles** that resonate (Deployment Strategist, Solutions Engineer [specific verticals], Customer Success [technical], etc.)
- **Seniority calibration** if needed (are you searching at the right level?)

**Step 6: Prescribed Next Steps**
Recommend one primary next action and 2-3 alternatives:
- **Primary**: Usually `decode` on a Strong Fit role if one exists (move it to active consideration)
- **Alternatives**: `resume` if the radar suggests a skill gap; `pitch` if positioning needs refinement to close seniority gaps; continue passive search with refined filters

### Signal Interpretation (Confidence Labels)

| Signal | Interpretation | Confidence |
|---|---|---|
| "We're finding [X] roles consistently" | Search is working, radar resonates with this theme | HIGH |
| "One role felt like [Y], but most don't" | Single data point, needs more evidence | LOW |
| "I felt under/overqualified" | Seniority calibration signal, may affect search filters | MEDIUM |
| "The mission didn't feel aligned" | Positioning/values signal, indicates priority rank for role consideration | HIGH |

### Anti-Patterns to Watch For

- **Spray-and-apply thinking**: "We found 8 jobs, so I should apply to all 8." Wrong. Rank them by fit. Best two get full prep. Next two get lighter research. Bottom four get skipped. Depth beats volume.
- **Overweighting single dimensions**: "It has a great mission, so I'll apply even though it's 80% infrastructure." No. Strong fit requires balance.
- **Seniority math confusion**: "I felt underprepared, so I should apply anyway and learn on the job." Sometimes true (Investable Stretch). Often wrong (Long-Shot Stretch). This command helps you distinguish.
- **Tech stack as proxy for fit**: "I don't know that stack, so I can't do the role." True only if the stack is core to the role. If the role is Deployment Strategist and it happens to use Go, the stack is secondary.

### When to Run This Command

- After the first weekly digest (end of week 1)
- Quarterly, to reassess search strategy
- After 5-10 new jobs have been discovered
- When you notice you're spending time on roles that don't feel right ("Why am I even looking at this?")
- Before pivoting search strategy (e.g., "I'm going to focus on SolEng")

### Output Schema

```
# Search Reflection — [Date]

## Jobs Discovered
[N jobs total; date range]

## Fit Assessment
### [Company] — [Role]
- Tangibility: [Strong / Weak + why]
- Mission alignment: [Strong / Weak + why]
- Stakeholder interface: [Strong / Weak + why]
- Seniority fit: [Strong / Weak + why]
- Tech stack: [Strong / Weak + why]
- **Fit Verdict**: [Strong Fit / Investable Stretch / Long-Shot Stretch / Weak Fit]
- **Next move**: [Decode / Research / Skip]

[repeat for each job]

## Patterns
### What's Resonating
- [1-3 themes that appear in Strong Fit jobs]
- Evidence: [which roles exemplify this]

### What's Noise
- [1-3 patterns in Weak/Long-Shot jobs]
- Evidence: [which roles show this]

### Seniority Insight
- [Your assessment: under/overqualified/aligned; for which role types]

### Tech Stack Insight
- [Any skill gaps recurring? Or is the stack aligned?]

## Refined Search Strategy
- **Positive keywords**: [to emphasize in radar]
- **Negative keywords**: [to filter out]
- **Company types**: [focus areas]
- **Role titles**: [what resonates]
- **Seniority calibration**: [if needed]

## Recommended Next
**Primary**: [Command] — [reason]
**Alternatives**: [Command], [Command]
```

### Dependencies

This command pairs with:
- `triage` — assign fit verdicts to individual discovered issues before running search-reflection. Triage feeds the pattern analysis with verdicts already assigned, making the pattern extraction in Step 4 richer.
- `decode` — drill deeper on specific Strong Fit or Investable Stretch roles
- `prep` — prepare for a specific role if interview is scheduled
- `resume` / `pitch` — adjust positioning if radar reveals seniority/messaging gaps
- `research` — lightweight company research for a role that's flagged as interesting but not yet fully known

### Config Integration

After running a full `search-reflection` session:
1. Extract the refined search strategy (positive keywords, negative filters, role titles to emphasize)
2. Update `search-config.json` in the repo root with:
   - `positive_signals`: the themes that appear in Strong Fit jobs
   - `negative_filters`: patterns to exclude (e.g., "infrastructure", "developer tools")
   - `role_titles`: only if you're recommending a shift in which roles to search
   - `last_updated`: today's date
   - `updated_by`: "search-reflection"
3. Commit and push the updated config to activate it on the next scanner run (Monday/Thursday 8am ET)

**Note to user**: Changes to `search-config.json` take effect on the next scheduled scanner run. If you want to test immediately, you can trigger the job manually via GitHub Actions → `job_scanner.yml` → `Run workflow`.

### Notes for Skill Author

- Query GitHub issues with the `discovered` label
- Parse role, company, source, fit verdict from issue body
- Display jobs in summary format before diving into assessment
- **One dimension at a time** when asking Liam about fit — don't overwhelm with all five at once
- When extracting patterns, look for themes in Strong Fit jobs (what's working) and Weak Fit jobs (what's noise)
- Recommend depth-appropriate next steps — if only 2 jobs, `decode` the strong one; if 10+ jobs, maybe `progress` first to build a triage framework
- At the end of the reflection, write the updated `search-config.json` file (see Config Integration section above)
- Always end with a prescribed next step (Rule 7 from CLAUDE.md)
