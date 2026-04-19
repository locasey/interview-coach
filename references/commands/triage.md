# triage — Quick JD Verdict Assignment

### Purpose

Fast fit verdict assignment for discovered GitHub issues. Lighter than `decode` — no 6-lens analysis, no competency map, no recruiter verification questions. Goal: "Is this worth spending time on?" in under 2 minutes per role.

Use `triage` to clear the backlog of undecided `discovered` issues. Use `decode` when you're ready to go deep on a specific role.

### Priority Check

- If no `kickoff`: Use coaching state context where available; proceed with known profile. Flag that fit assessments will be less precise without a full profile.
- If no discovered issues exist: "Nothing in the discovered queue. Come back after the next scanner run, or paste a JD directly."

### Required Inputs

- Issue number(s), "all" (all undecided discovered issues), or a pasted JD

### Tightened Fit Verdict Criteria

These criteria are calibrated to avoid verdict inflation. Apply them for `triage`, `decode`, and `search-reflection`.

| Verdict | Criteria — ALL must apply |
|---|---|
| **Strong Fit** | YoE within 1 year of stated minimum (or consulting explicitly qualifies AND gap ≤1yr); 80%+ of top competencies have **direct evidence** (not just frameable); no structural gaps (clearance, proprietary platform cert, degree requirement); domain match is HIGH confidence. |
| **Investable Stretch** | YoE gap 1–2 years with qualifying path (consulting qualifier, "may span levels," "or equivalent") OR 1 structural gap with specific story evidence to bridge it OR domain is adjacent but not exact OR 1–2 competencies partial. Worth applying with deliberate positioning. |
| **Long-Shot Stretch** | YoE gap >2 years without a qualifying path OR 2+ structural gaps OR required cert/platform/degree not met OR domain tangentially related only. Apply only with a referral or inside connection. |
| **Weak Fit** | Role type mismatch (e.g., SE = sales-engineering ≠ deployment); OR hard disqualifier (clearance required, proprietary platform as #1 requirement with no cert path, citizenship); OR technical bar requires 12+ months of new skill development; OR mission/culture misalignment that affects performance. |

**Key calibration rule:** "Frameable" does not equal "match." A frameable gap still counts against the verdict. A role needs direct evidence for most top competencies to clear Strong Fit. Narrative bridging earns Investable Stretch at best.

### Logic / Sequence

**Step 1: Load Issues**
- If given issue number(s): fetch those issues from GitHub, parse company/role/signals/notes/source from body.
- If "all": fetch all open issues with `discovered` label that have no fit verdict label (`strong-fit`, `investable-stretch`, `long-shot-stretch`, `weak-fit`, `not-interested`) — i.e., still `Pending`.
- If JD pasted directly: treat as a new undiscovered role; assess without creating/updating an issue unless asked.

**Step 2: Assess Each Role**
For each role, apply the tightened fit criteria against the candidate's profile from `coaching_state.md`. This is non-interactive — Claude assesses, Liam confirms or overrides. Do not ask for input role-by-role.

For each role, produce:
```
### [Company] — [Role]
**Verdict**: [Strong Fit / Investable Stretch / Long-Shot Stretch / Weak Fit / Not Interested]
**Why**: [2 sentences — what matches, what's the key gap or flag]
**Action**: [Decode next | Research first | Backlog | Close]
[GitHub issue #N — will update label + fit verdict field]
```

When evidence is ambiguous or the JD is sparse, say so rather than guessing. Use LOW confidence framing: "Limited signals in this JD — treating as [verdict] pending more info."

**Step 3: Confirm or Override**
Present all verdicts together. Ask once: "Does this look right? Any overrides?" Liam can batch-confirm ("looks right") or correct individual items.

**Step 4: Apply Updates**
For each confirmed verdict:
- Update GitHub issue: add the fit verdict label (`strong-fit`, `investable-stretch`, `long-shot-stretch`, `weak-fit`, `not-interested`) and update the `**Fit Verdict:**` field in the issue body from "Pending" to the verdict.
- For Close verdicts: close the issue as `not_planned`.

**Batch Close Confirmation**: Before closing any issues, list all roles marked Close and confirm once: "Closing [N] issues: [list]. Proceed?" Close only after confirmation.

**Step 5: Update Coaching State**
Append or update the `Job Search Radar` section in `coaching_state.md` — specifically the Discovered Jobs Summary table. Update fit verdicts for triaged roles. Do NOT create full JD Analysis entries — that's `decode`'s job.

### Output Schema

```markdown
## Triage: [N] Role(s) — [Date]

### [Company] — [Role]
**Verdict**: [Strong Fit / Investable Stretch / Long-Shot Stretch / Weak Fit / Not Interested]
**Why**: [2 sentences]
**Action**: [Decode next | Research first | Backlog | Close]
[GitHub issue #N — will update]

[repeat for each role]

---

**Confirmed?** Reply "yes" to apply all updates, or tell me which verdicts to adjust.

[After confirmation:]

**Updates applied**: [N] issues updated, [N] closed.

**Recommended next**: `decode [company]` for the highest-fit role. **Alternatives**: `research [company]`, `triage` (more issues).
```

### What Triage Is Not

- **Not a decode**: No 6-lens analysis, no competency map, no question predictions, no recruiter verification questions. If you want those, run `decode`.
- **Not a batch comparison**: Triage assigns verdicts individually. For cross-JD pattern analysis and sweet-spot identification, run `search-reflection`.
- **Not interactive per-role**: One confirmation at the end, not one question per role.

### Dependencies

Pairs with:
- `decode` — drill deeper on roles that triage marks as Strong Fit or Investable Stretch
- `search-reflection` — analyze patterns across all triaged roles; triage feeds the pattern analysis with verdicts already assigned
- `research` — lightweight company research for Investable Stretch roles before committing to a full decode

### Coaching State Integration

After triage, update `coaching_state.md`:
- Job Search Radar > Discovered Jobs Summary table: update Fit Verdict column for triaged roles
- Do NOT create JD Analysis sections — triage is a verdict, not a full analysis

**GitHub issue updates:**
- Add fit verdict label
- Update `**Fit Verdict:**` field in issue body
- Close `weak-fit` and `not-interested` issues as `not_planned` (after batch confirmation)
