# Architecture, Lifecycle & Human-in-the-Loop Governance

This document explains how **Projects First Agent Skills** works end to end: how requirements flow into technical design and verified code, **where human approval is required**, **where that approval is recorded**, and how local scripts and GitHub Actions CI detect drift or bypass attempts.

---

## 1. End-to-End 3-Phase Architecture

Every change moves through three gated phases, governed by four always-on skills (`agent-grounding`, `agent-guardrails`, `agent-self-review`, and `req-clarify`).

```mermaid
flowchart TD
    subgraph ALWAYS["Always-On Guardrails (Every Phase)"]
        AG["agent-grounding<br/>Cite file:line or URL + date"]
        AH["agent-guardrails<br/>HITL checkpoints & prompt-injection defense"]
        AS["agent-self-review<br/>Fix all Major / High / Medium until clean"]
        AC["req-clarify<br/>Ask max 3 structured questions"]
    end

    subgraph P1["Phase 1: Requirements (requirements/)"]
        R1["req-start & req-discovery<br/>01-discovery.md · open-questions.md"]
        R2["req-market-research & req-business<br/>02-market.md · 03-brd.md (BR)"]
        R3["req-compliance · req-standards · req-integrations<br/>04-compliance.md (CR) · 04-integrations.md (IR)"]
        R4["req-logic-and-ai · req-risk · req-security · req-quality<br/>05-logic.md (LR) · 05-risk.md (RR/SR) · 05-nfr.md (NF)"]
        R5["req-product<br/>06-prd.md (US + AC:)"]
        R6["req-review<br/>07-readiness-review.md → GATE: PASS"]
        H1(["HUMAN APPROVAL #1<br/>req-confirm readback + terminal run:<br/>confirm_requirements.py [--profile | --delta]"])
        G1{"HARD GATE 1<br/>check_requirements.py --gate<br/>Verifies locked profile, file &amp; per-ID SHA-256 digests<br/>in requirements/confirmation.json"}

        R1 --> R2 --> R3 --> R4 --> R5 --> R6 --> H1 --> G1
    end

    subgraph P2["Phase 2: Technical Design (design/)"]
        D1["design-start & design-impact<br/>01-impact.md (IM + evidence: path:line)"]
        D2["design-architecture<br/>02-architecture.md (DC, HLD, LLD, Sequence)<br/>03-data-model.md (ERD)"]
        DG["Companion skills where applicable<br/>design-backend · design-frontend"]
        D3["design-deployment<br/>04-deployment.md (Env vars, Secrets, Rollback)"]
        D4["design-test-plan<br/>05-test-plan.md (TC across 7 test kinds)"]
        D5["design-delivery-plan<br/>06-delivery-plan.md (PH + Exit + Rollback)"]
        D6["design-review<br/>07-design-review.md → DESIGN: PASS<br/>+ Requirements: 16-char fingerprint"]
        G2{"HARD GATE 2<br/>check_design.py --gate<br/>Verifies profile files, Must coverage, diagrams,<br/>secrets, requirements fingerprint &amp; human agreement"}
        H2(["HUMAN APPROVAL #2<br/>Human reviews diagrams, High impacts,<br/>decisions, phases & irreversible steps,<br/>then runs confirm_design.py"])

        D1 --> D2 --> D3 --> D4 --> D5 --> D6 --> H2 --> G2
        DG -.-> D2
        DG -.-> D3
        DG -.-> D4
    end

    subgraph P3["Phase 3: Engineering & Release (One PH at a Time)"]
        E1["Build next PH phase<br/>dev-code-reuse · dev-testing · dev-bugfix"]
        E2["Browser E2E in Chromium<br/>dev-e2e-playwright · scripts/make_gifs.py<br/>Local e2e-evidence/ (gitignored)"]
        E3["Self-Review Loop<br/>agent-self-review (fix Major/High/Medium)"]
        E4["PR Review & CI Enforcement<br/>req-pr-review · .github/workflows/requirements.yml"]
        H3(["HUMAN APPROVAL #3<br/>Human reviews phase evidence & PR,<br/>approves and merges to main"])

        E1 --> E2 --> E3 --> E4 --> H3
    end

    G1 -- "PASS" --> D1
    G1 -- "FAIL / ID diff shown → --delta" --> R6
    G2 -- "PASS, confirmation merged" --> E1
    H2 -- "Needs req change" --> R1
    H3 -- "Next PH phase" --> E1
```

> **Exception for targeted bug fixes:** A bug fix that strictly restores already-confirmed behaviour without changing an interface, stored data, configuration, or permissions can use `dev-bugfix` directly without creating a new `design/` plan. In CI, a person allows this by adding the `no-design-needed` label. The requirements gate still applies.

### Backend and frontend design guidance

| Companion skill | Design decisions | Verification in `05-test-plan.md` |
| --- | --- | --- |
| [Backend design](../.agents/skills/design-backend/SKILL.md) | Justify adopted patterns against the confirmed requirements. Record tenant boundaries, cache behaviour, retry and deduplication rules, and observability in the architecture, data and deployment plans as applicable. See [system design](../policies/system-design.md) and [backend architecture](../policies/backend-architecture.md). | Cover concurrent duplicate requests, a timeout after an operation succeeds, and a crash between the database commit and event publication where those failure modes apply. |
| [Frontend design](../.agents/skills/design-frontend/SKILL.md) | For browser UIs, record library and licence decisions, accessibility targets, and the boundary between server-only and browser-visible data in the architecture. See the [frontend UI policy](../policies/frontend-ui.md). | Cover critical journeys and refusal states in Chromium. Combine automated accessibility scans with keyboard and assistive-technology checks. |

`design-review` checks that the adopted patterns and libraries serve confirmed requirements or address a concrete bottleneck. The design gate checks file structure, traceability and coverage. A person reviews the decisions before implementation.

---

## 2. Human Approval Checkpoints & Where Approvals Are Recorded

A core principle of this kit is that **an AI agent can draft, check, and review, but only a human can approve, confirm, or merge**.

| Checkpoint | When It Fires | What the AI Agent Cannot Do | How a Human Approves | Where Approval Is Recorded | How Tampering or Drift Is Caught |
| --- | --- | --- | --- | --- | --- |
| **1. Requirements Confirmation** | After `requirements/07-readiness-review.md` records `GATE: PASS`, before any `design/` or product code | Cannot run `scripts/confirm_requirements.py` (requires interactive TTY and is denied in `.claude/settings.json`); cannot create or edit `requirements/confirmation.json` or downgrade its locked profile | Reads the one-page plain-language readback (`req-confirm`), then runs `python3 scripts/confirm_requirements.py [--profile lite\|standard\|strict]` (or `--delta` on later edits) in their own terminal and types their name | **`requirements/confirmation.json`** — stores `profile`, `confirmed_by`, ISO `date`, SHA-256 digests of the profile's confirmed files, and per-ID requirement hashes | `scripts/check_requirements.py --gate` recomputes file and per-ID SHA-256 hashes (`\r\n` normalized to `\n`). Any edit invalidates confirmation, reports which IDs changed, and fails CI |
| **2. Technical Design Sign-Off** | After `design/07-design-review.md` records `DESIGN: PASS`, before product code | Cannot bend a confirmed requirement to fit a design; must not run `scripts/confirm_design.py` (needs an interactive terminal and is denied in `.claude/settings.json`) or write `design/confirmation.json` | Reviews Mermaid HLD/LLD/Sequence/ERD diagrams, `High` impacts, architectural decisions, phases, and irreversible steps, then runs `python3 scripts/confirm_design.py` in their own terminal and types their name | **`design/confirmation.json`** (`agreed_by`, ISO `date`, SHA-256 digests of the design files), plus `DESIGN: PASS` and the `Requirements:` fingerprint in `design/07-design-review.md` | `scripts/check_design.py --gate` recomputes the design digests and the requirements fingerprint. Any change to either needs a new review or agreement, except new rows in the Results, Performance baseline and Manual results tables |
| **3. High-Risk Action HITL** | Any phase (`agent-guardrails`) | Must pause before destructive/data-loss actions, auth/billing/compliance changes, new third-party APIs or AI models, external publishes, or unapproved scope/legal/money trade-offs | Gives explicit approval in chat, issue, or PR before the agent executes | Conversation decision, `requirements/open-questions.md` / updated requirement files, or PR comment | Enforced by `agent-guardrails`, `req-clarify`, `agent-self-review`, and `req-pr-review` |
| **4. Phase & Pull Request Merge** | End of each delivery phase (`PH`) and before merging to `main` | Cannot approve or merge PRs; cannot weaken tests or disable CI checks | Reviews test results, applicable local Chromium evidence, the PR diff, and CI status before approving and merging | **GitHub Pull Request** review approval, merge commit, and GitHub Actions `check` run | [CI](../.github/workflows/requirements.yml) runs skill sync, unit tests, and format checks on every PR. The confirmation gates depend on the changed paths. |

### Approval Sequence (Confirmation & Fingerprint Handshake)

```mermaid
sequenceDiagram
    actor Human
    participant Agent as AI Coding Agent
    participant Confirm as scripts/confirm_requirements.py
    participant ReqGate as scripts/check_requirements.py
    participant DesignGate as scripts/check_design.py
    participant CI as GitHub Actions (requirements.yml)

    Agent->>Human: Plain-language readback (req-confirm)
    Human->>Confirm: Runs in interactive terminal (TTY) with [--profile | --delta] & types name
    Confirm->>Confirm: Validates profile structure, GATE: PASS, no blocking Q, no UNVERIFIED Must
    Confirm-->>Human: Writes requirements/confirmation.json (profile, name, date, file & per-ID SHA-256 hashes)

    Agent->>ReqGate: python3 scripts/check_requirements.py --gate
    ReqGate-->>Agent: PASS (locked profile + file & per-ID digests match confirmation.json)

    Note over Agent: Applies backend or frontend guidance where relevant while drafting profile design files
    Agent->>DesignGate: Runs --fingerprint
    DesignGate-->>Agent: 16-char SHA-256 fingerprint of the profile's confirmed requirement files
    Agent->>Agent: Records DESIGN: PASS + Requirements: <fingerprint> in 07-design-review.md
    Agent->>Human: Presents diagrams, High impacts, decisions, phases & irreversible steps
    Human->>Human: Runs confirm_design.py in own terminal, which writes design/confirmation.json
    Agent->>DesignGate: python3 scripts/check_design.py --gate
    DesignGate-->>Agent: PASS (Must coverage, diagrams, secrets, fingerprint and agreement verified)
    Human->>CI: Merges the confirmations before any product code

    Agent->>CI: Opens Pull Request for PH-1 (after agent-self-review + req-pr-review)
    CI->>CI: Runs check_changes.py from the base commit
    CI->>ReqGate: Enforces --gate (for design/ or product changes)
    CI->>DesignGate: Enforces --gate (for product changes, unless labelled no-design-needed)
    CI-->>Human: Reports check status
    Human->>CI: Reviews diff & approves merge to main
```

### Exact Record Formats

#### 1. `requirements/confirmation.json` (written only by a human via `scripts/confirm_requirements.py`)
```json
{
  "profile": "strict",
  "confirmed_by": "Ada Lovelace",
  "date": "2026-12-28",
  "files": {
    "01-discovery.md": "<sha256-hex>",
    "02-market.md": "<sha256-hex>",
    "03-brd.md": "<sha256-hex>",
    "04-compliance.md": "<sha256-hex>",
    "04-integrations.md": "<sha256-hex>",
    "05-logic.md": "<sha256-hex>",
    "05-risk.md": "<sha256-hex>",
    "05-nfr.md": "<sha256-hex>",
    "06-prd.md": "<sha256-hex>",
    "07-readiness-review.md": "<sha256-hex>",
    "open-questions.md": "<sha256-hex>"
  },
  "items": {
    "BR-1": "<sha256-hex>",
    "US-1": "<sha256-hex>"
  }
}
```
- `profile` locks the governance tier (`lite`, `standard`, or `strict`; defaults to `strict` if omitted in older files). Passing `--profile` to `check_requirements.py --gate` cannot override or downgrade a confirmed profile; CI can enforce a minimum tier with `--min-profile <lite|standard|strict>`.
- `items` stores normalized SHA-256 digests per requirement ID (text + `AC:` lines) so `check_requirements.py --gate` reports the exact IDs that changed and `confirm_requirements.py --delta` lets the human review and re-sign only the delta.

#### 2. `design/07-design-review.md` verdict lines (checked by `scripts/check_design.py --gate`)
```markdown
Requirements: a1b2c3d4e5f67890
DESIGN: PASS
```
- `Requirements:` must match the 16-character hex digest printed by `python3 scripts/check_design.py --fingerprint`.
- `DESIGN: PASS` is valid only when `check_design.py` reports zero errors and no `Major`, `High`, or `Medium` findings remain open.

---

## 3. End-to-End Traceability Model

Every artifact links back to confirmed business goals through machine-checked IDs:

```mermaid
flowchart LR
    BR["BR-N<br/>Business<br/>03-brd.md"] --> CR["CR-N<br/>Compliance<br/>04-compliance.md"]
    BR --> IR["IR-N<br/>Integrations<br/>04-integrations.md"]
    BR --> LR["LR-N<br/>Logic & AI<br/>05-logic.md"]
    BR --> RR["RR-N<br/>Risk<br/>05-risk.md"]
    BR --> NF["NF-N<br/>Quality / NFR<br/>05-nfr.md"]
    BR --> US["US-N + AC:<br/>User Stories<br/>06-prd.md"]

    CR --> SR["SR-N<br/>OWASP Security<br/>05-risk.md / 05-nfr.md"]
    RR --> SR
    BR --> SR

    US --> IM["IM-N<br/>Impact + evidence:<br/>01-impact.md"]
    US --> DC["DC-N<br/>Component<br/>02-architecture.md"]
    SR --> DC
    RR --> DC

    IM -->|"High / Medium must be tested"| TC["TC-N + Expect:<br/>7 Test Kinds<br/>05-test-plan.md"]
    US -->|"Every Must tested"| TC
    SR -->|"security test"| TC
    CR -->|"compliance test"| TC
    DC -.->|"Verify adopted design decisions"| TC

    DC -->|"Every DC delivered"| PH["PH-N + Exit: + Rollback:<br/>Delivery Phases<br/>06-delivery-plan.md"]
    TC -->|"Every TC run at exit"| PH
    PH --> CODE["Product Code &<br/>Automated Tests / E2E"]
```

### What `scripts/check_design.py --gate` Enforces Automatically
1. **Requirements gate passes first** (all files for the locked profile confirmed and unchanged; respects `--min-profile` if set).
2. **Required design files for the active profile exist** (`lite`: 4 files, `standard`: 6 files, `strict`: all 7 files `01-impact.md`..`07-design-review.md`) with zero `<fill: ...>` placeholders and zero `UNVERIFIED` claims.
3. **Complete `Must` coverage** (all profiles):
   - Every non-`BR` `Must` requirement is delivered by at least one `PH` phase and covered by at least one `TC` test case.
   - Every `US` `Must` is served by at least one `DC` component.
   - Every `SR` `Must` has a `security` test; every `CR` `Must` has a `compliance` test.
4. **No orphaned work** (all profiles): every `DC` belongs to a `PH`; every `TC` is run at a `PH` exit; every `High` or `Medium` `IM` side effect (when present) has a `TC`.
5. **Required diagrams & tables**: Mermaid `flowchart` in `02-architecture.md` (all profiles); `sequenceDiagram` and `04-deployment.md` variable table (`standard` & `strict`); `erDiagram` in `03-data-model.md` (`strict`). Whenever `04-deployment.md` exists, every row marked `Secret: yes` must have `Default: none` in all profiles.
6. **Required test kinds accounted for**: `lite` (`unit`, `integration`, `security`), `standard` (`+ e2e`, `regression`), `strict` (all 7 kinds including `performance`, `compliance`)—each either present as a `TC` or explicitly justified with `N/A <kind>: <reason>`.
7. **Freshness**: `07-design-review.md` has `DESIGN: PASS` and a `Requirements:` fingerprint matching the current confirmed requirements.
8. **Agreement**: `design/confirmation.json` matches the design files as they are now.

### What `scripts/check_changes.py` Enforces on a Pull Request
| Change | Needs |
| --- | --- |
| The kit's own named files, agent skills and rules, and documents or pictures under `docs/`, `policies/`, `domains/`, `requirements/`, `delivery/` and `ops/` | No gate |
| `design/*.md` and `design/confirmation.json` | Requirements gate |
| Everything else, including `scripts/deploy.sh`, `.github/workflows/deploy.yml` and web pages under `docs/` | Requirements and design gates |
| Either `confirmation.json` together with product code | Refused. Merge the confirmation first |
| A fix that a person labelled `no-design-needed`, with no change under `design/` | Requirements gate only |

CI runs it from the base commit, so editing a gate script in a pull request doesn't change the check on that pull request. The one exception is the pull request that first adds `check_changes.py`: it is checked with its own copy, and CI prints a warning. The script also prints `REVIEW <file>` for each changed file that controls a gate or records an approval.

**Known limit:** GitHub reads the workflow file itself from the pull request, so a person must read every change under `.github/`. A trigger that reads it from the default branch exists (`pull_request_target`), but GitHub [blocks it by default in public repositories](https://github.blog/changelog/2026-11-02-pull_request_target-blocked-by-default-december-2/) since 2 December 2026 (checked 29 December 2026).

### What `scripts/check_evidence.py` Checks
Every `TC` planned for a phase has a passing test with that ID in its name in a JUnit XML report, and no test with that ID failed. A `TC` whose tests were all skipped, or never ran, fails. A manual test needs a complete row under "Manual results" in `05-test-plan.md`. Add it after your own test step, in the same CI job:

```sh
python3 scripts/check_evidence.py --phase PH-1 --report test-results.xml
```

It is not in the kit's workflow, because the kit doesn't know your test command. It trusts the report, so a person still reads the tests.

---

### What `scripts/report_status.py` Prints
A traceability matrix (requirement, component, tests with results, phase) and a one-page status (scope, progress, top risks, cost, decisions waiting). Both are made from `requirements/`, `design/` and the JUnit reports you pass, and it writes no files.

```sh
python3 scripts/report_status.py --report test-results.xml
python3 scripts/report_status.py --check --report unit.xml --report e2e.xml
```

A requirement shows `passed` only when every test planned for it passed. `--check` fails if any Must isn't proven. To show the page on a pull request, add the output to `$GITHUB_STEP_SUMMARY` in your own test job.

### What `scripts/check_release.py --gate` Checks
Run it in your release pipeline before the step that deploys to production: `python3 scripts/check_release.py --gate --release <name>`.

| Profile | Needs |
| --- | --- |
| All | The requirements and design gates, and a release record with the build, passed test evidence with links, a rollback trigger and steps, and a named approver |
| `standard` | Also the changes, rollout stages, monitoring and rehearsed rollback in the record, plus `ops/environments.md` and `ops/supply-chain.md` |
| `strict` | Also `ops/infrastructure.md`, `ops/slo.md`, `ops/incident-plan.md` and `ops/resilience.md`, with every drill passed and not overdue |

The record is `ops/releases/<name>.md`, or the Jira plans in `delivery/releases/`, which are then checked as below. An environment file that gives an agent write access to production fails in every profile, and in CI on every pull request.

**Known limits:** it reads what the files say. It can't see the real permissions in your cloud account, run a scan or a drill, or tell whether an approval is genuine. A person opens the links and decides.

---

### Optional: What `scripts/check_delivery.py` Checks
Only for teams using the Jira, Confluence and release track (`delivery/`). It reads local files and never contacts Atlassian.
1. **Story** (`--story KEY`): a `STORY: READY` file answers every topic with a source, has no `Gap`, a complete API table, and names requirement IDs that exist.
2. **Staging** (`--release NAME --to staging`): every section is filled, secrets show only where they are stored, contacts hold no email address, and no known issue is Major.
3. **Production** (`--to production`): staging tests have results, every role's sign-off is recorded with a date and link, and the build and tickets match staging.

These are extra records, not a replacement for the requirements confirmation, the design agreement or the person who deploys. The script can't tell whether a recorded sign-off is genuine. CI checks the format and READY stories; run the release checks in your deployment pipeline if they should block a deployment.

---

## 4. Defense-in-Depth Enforcement Layers

The kit does not rely on prompts alone—it layers four independent controls:

| Layer | Mechanism | What It Protects |
| --- | --- | --- |
| **1. Cross-Tool Instructions** | `AGENTS.md`, `CLAUDE.md`, `.cursor/rules/requirements-gate.mdc`, `.github/copilot-instructions.md`, `.github/instructions/*.md`, `.github/prompts/*.md` | Keeps Claude Code, Codex, Cursor, Copilot, and other agents aligned on the same rules and canonical skills in `.agents/skills/` |
| **2. Tool Permission Deny Rules** | `.claude/settings.json` | Explicitly denies Claude Code from reading `.env`, `.env.*`, `**/*.pem`, `**/*.key`, `playwright/.auth/**`, editing either `confirmation.json`, or executing `scripts/confirm_requirements.py` or `scripts/confirm_design.py` |
| **3. Local Zero-Dependency Scripts** | `scripts/confirm_requirements.py`, `scripts/check_requirements.py`, `scripts/confirm_design.py`, `scripts/check_design.py`, `scripts/check_changes.py`, `scripts/check_evidence.py`, `scripts/report_status.py`, `scripts/check_release.py`, `scripts/check_delivery.py` (optional track), `scripts/install.py`, `scripts/sync_skills.py`, `scripts/make_gifs.py` | Enforces interactive TTY confirmation, locked governance profiles, SHA-256 file & per-ID tamper detection, `--delta` re-confirmation, design coverage, fingerprint binding, safe idempotent repo installation, and `.agents/skills/` ↔ `.claude/skills/` parity using Python 3 stdlib only |
| **4. CI & Branch Protection** | `.github/workflows/requirements.yml` | On every PR, first runs `check_changes.py` from the base commit: design changes need the requirements gate, and product changes need both gates. Then runs skill sync, unit tests, and format checks, which also run on every push to `main` |

---

## 5. Shared Review Severity Scale & Local E2E Evidence

### Shared Severity Scale (`agent-self-review`, `req-review`, `design-review`, `req-pr-review`)

| Severity | Meaning | Required Action |
| --- | --- | --- |
| **Major** | Harm to people, money, or data; secret leaked; law broken; main task fails | Must fix before `GATE: PASS`, `DESIGN: PASS`, or calling work finished |
| **High** | Security flaw, wrong result, lost work, broken existing behaviour, or untested `Must` | Must fix before `GATE: PASS`, `DESIGN: PASS`, or calling work finished |
| **Medium** | Fails in a realistic edge case, misleads someone, contradicts another file, or leaves risky behaviour untested | Must fix before `GATE: PASS`, `DESIGN: PASS`, or calling work finished |
| **Low** | Works, but could be clearer or tidier | List it; fix only if small and safe |

### Browser E2E Evidence Pipeline (`dev-e2e-playwright`)
1. Copy `playwright.config.ts`, `evidence.ts`, and `example.spec.ts` from `.agents/skills/dev-e2e-playwright/`.
2. Tag Chromium tests with `TC` and `US` IDs from `design/05-test-plan.md`.
3. Run Playwright and optionally convert videos to GIFs with `python3 scripts/make_gifs.py` (requires `ffmpeg`).
4. Visual evidence stays local in `e2e-evidence/` (gitignored) and auth storage stays in `playwright/.auth/` (gitignored and denied in `.claude/settings.json`) so screenshots, recordings, and session cookies are never committed.
