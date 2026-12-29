<p align="center">
  <img src="docs/banner.png" alt="Projects First Agent Skills — Requirements Gate to Design Gate to Verified Code" width="100%">
</p>

<h1 align="center">Projects First Agent Skills</h1>

<p align="center">
  <strong>Stop AI coding agents from building the wrong thing: enforce human-confirmed requirements, OWASP security, and a verified design gate before product code is written.</strong>
</p>

<p align="center">
  <a href="https://github.com/ekanatha-urivakili/projects-first-agent-skills/actions/workflows/requirements.yml"><img src="https://github.com/ekanatha-urivakili/projects-first-agent-skills/actions/workflows/requirements.yml/badge.svg" alt="Requirements checks"></a>
  <a href="https://github.com/ekanatha-urivakili/projects-first-agent-skills/releases/latest"><img src="https://img.shields.io/github/v/release/ekanatha-urivakili/projects-first-agent-skills" alt="Latest release"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue.svg" alt="MIT license"></a>
  <a href="CONTRIBUTING.md"><img src="https://img.shields.io/badge/PRs-welcome-brightgreen.svg" alt="PRs Welcome"></a>
</p>

---

## The problem this kit solves

Most AI coding failures start with ambiguous scope, not bad syntax. Given a short prompt, an agent will confidently invent business rules, skip OWASP authorisation checks, violate third-party API terms, or bypass human review—and markdown prompt instructions alone are easy for an LLM to ignore.

**Projects First Agent Skills** combines **44 modular agent skills** with **zero-dependency Python gates, interactive TTY confirmations for both requirements and design, SHA-256 tamper detection, base-commit PR gate enforcement, JUnit test-evidence checks, a release gate, and GitHub Actions CI** so your agent clarifies scope, works from human-confirmed requirements (in `lite`, `standard`, or `strict` tiers) and a human-agreed design, and verifies every `Must` requirement with automated tests before merging and releasing code.

---

## 60-second before-and-after example

Suppose someone asks an AI coding agent:
> *"Build an invoice approval endpoint so our ops team can pay vendors faster."*

| Without this kit | With this kit (`lite` or `strict` profile) |
| --- | --- |
| Agent immediately writes `POST /invoices/:id/pay` with no ownership check, no spend cap, no idempotency key, and no human approval step. | **1. Clarify (`req-clarify`):** Logs blocking questions in `requirements/open-questions.md` (*Max auto-pay limit? Multi-tenant isolation? Idempotency on retry?*). Coding is blocked until answered. |
| No acceptance criteria or security threat model; bugs and OWASP BOLA flaws surface in production. | **2. Confirm (`req-review` -> `confirm_requirements.py`):** Produces traceable IDs (`BR-1`, `RR-1`, `SR-1` OWASP object auth, `US-1` + Given/When/Then `AC:`), passes `GATE: PASS`, and locks SHA-256 file + per-ID hashes in `confirmation.json` via human TTY. |
| Agent refactors unrelated modules and skips negative security tests. | **3. Design, Build & Verify (`confirm_design.py` -> `check_design.py --gate` -> `check_evidence.py`):** Maps `US-1`/`SR-1` to component `DC-1`, tests `TC-1` (unit), `TC-2` (integration), `TC-3` (security 403 check), and delivery phase `PH-1` (`Exit:` + `Rollback:`). Human signs off on the design before product code starts, and `check_evidence.py` verifies `TC-1`–`TC-3` actually passed in JUnit XML before `PH-1` is presented. |

<p align="center">
  <img src="docs/demo-profiles-terminal.gif" alt="Antigravity Terminal Demo — lite, standard, and strict governance profiles plus --delta re-confirmation" width="100%">
</p>
<p align="center">
  <em>Live terminal walkthrough of the invoice approval example across <code>lite</code>, <code>standard</code>, and <code>strict + --delta</code> — <a href="docs/demo-profiles-terminal.mp4">Watch full 720p MP4 (570 KB)</a></em>
</p>

---

## The artifacts the agent produces

Before product code is written, the kit produces a small, machine-checked set of Markdown files and two confirmation files that a person creates:

```text
requirements/
  open-questions.md        # Blocking questions that must be answered before confirmation
  01-discovery.md          # Problem, users, scope, non-goals (and BR-N in lite profile)
  05-risk.md               # Risk bounds (RR-N) and OWASP security controls (SR-N)
  06-prd.md                # Prioritized user stories (US-N) with Given/When/Then AC: lines
  07-readiness-review.md   # Readiness audit ending with GATE: PASS
  confirmation.json        # A person's confirmation via TTY: profile, name, date, file & per-ID SHA-256 hashes
design/
  02-architecture.md       # Mermaid flowchart + components (DC-N) traced to US/SR/RR
  05-test-plan.md          # Test cases (TC-N + Expect:) covering every Must & security control
  06-delivery-plan.md      # Delivery phases (PH-N + Exit: + Rollback:)
  07-design-review.md      # DESIGN: PASS + 16-char Requirements: fingerprint
  confirmation.json        # A person's agreement to the design: name, date, file hashes
e2e-evidence/              # Local Chromium screenshots & GIFs (gitignored, never committed)
```

*(In `standard` and `strict` profiles, additional requirement and design files such as `01-impact.md`, `03-data-model.md`, `04-compliance.md`, and `04-deployment.md` are also enforced. Teams using the optional Jira, Confluence & release track also write `delivery/stories/<KEY>.md` and `delivery/releases/`.)*

What the machine-checked lines look like:

```markdown
# requirements/05-risk.md & 06-prd.md
- [BR-1] Must: Reduce manual invoice payout time by 50% (source: ops lead)
- [RR-1] Must: Require human approval for payouts above $5,000 (source: finance, trace: BR-1)
- [SR-1] Must: Enforce server-side tenant & object authorisation on invoice payouts (source: OWASP API1, trace: RR-1)
- [US-1] Must: Approve and trigger vendor payout with idempotency key (source: ops lead, trace: BR-1)
  AC: Given an approved invoice and duplicate request key, when submitted twice, then only one payout is created.

# design/05-test-plan.md & 06-delivery-plan.md
- [TC-3] security: Cross-tenant user attempting payout is rejected (trace: SR-1)
  Expect: Returns 403 Forbidden and writes zero payout records.
- [PH-1] Phase: Implement guarded payout endpoint (trace: DC-1, US-1, RR-1, SR-1, TC-1, TC-2, TC-3)
  Exit: TC-1, TC-2, TC-3 pass.
  Rollback: Disable payout route flag and revert handler.
```

---

## Installation for each host

**Prerequisites:** Python 3 (standard library only—no packages to install) and an AI coding tool that reads project files.

### Option 1: Start a new project from this template
1. Click **Use this template** on GitHub (or download the [latest release](https://github.com/ekanatha-urivakili/projects-first-agent-skills/releases/latest)).
2. Open the repository in your AI coding tool and start Phase 1:
   - **Claude Code:** `/req-start`
   - **Codex:** `$req-start`
   - **Cursor / GitHub Copilot / other `AGENTS.md` hosts:** Ask *"Use the `req-start` skill to help me define requirements."*
3. Answer blocking questions in `requirements/open-questions.md`. When `requirements/07-readiness-review.md` records `GATE: PASS`, confirm in your terminal (pass `--profile lite` or `--profile standard` for lighter tiers; use `--delta` on later edits):
   ```sh
   python3 scripts/confirm_requirements.py
   python3 scripts/check_requirements.py --gate
   ```
4. Merge the confirmation, then run `design-start`. When `design/07-design-review.md` records `DESIGN: PASS`, read the design and agree to it in your terminal:
   ```sh
   python3 scripts/confirm_design.py
   python3 scripts/check_design.py --gate
   ```
5. Merge that confirmation too, then build one `PH` phase at a time. CI refuses product code in the same pull request as a confirmation.

> The starter deliberately fails `--gate` until requirements are complete, the review passes, and a human runs `scripts/confirm_requirements.py`.

### Option 2: Add the kit to an existing repository
Clone this repository locally and run the zero-dependency safe installer (preview first with `--dry-run`):
```sh
python3 scripts/install.py --target /path/to/your-repo --dry-run
python3 scripts/install.py --target /path/to/your-repo
```

What `scripts/install.py` does safely:
- Copies `.agents/skills/`, `.claude/skills/`, `.cursor/rules/`, `.github/instructions/`, `.github/prompts/`, `.github/workflows/requirements.yml`, `policies/`, `domains/`, and `scripts/`.
- Stops before changing anything if you edited a kit file, or already had a different file with the same name, and lists each one. Run it again with `--keep-local` or `--overwrite-local`.
- Records what it installed in `.agents/kit-manifest.json`. Projects on v1.3.0 or older have no record, so their first upgrade lists every kit file that changed: commit first, use `--overwrite-local`, then check `git diff` for your own edits.
- Seeds `requirements/open-questions.md` only if missing—never overwrites or deletes existing files in `requirements/` or `design/`.
- Merges into existing `AGENTS.md`, `CLAUDE.md`, and `.github/copilot-instructions.md` using idempotent sentinel markers instead of overwriting your rules. Put your own rules outside the markers: an edit between them counts as a local edit and stops the upgrade.
- Deep-merges `.claude/settings.json` `permissions.deny` rules without dropping your existing permissions.

---

## How the workflow works

Every feature flows through three gated phases—with explicit **Human Approval Checkpoints** separating requirements, technical design, and merged code, plus an optional Jira-to-production delivery track.

```mermaid
flowchart TD
    subgraph P1["Phase 1: Requirements (requirements/)"]
        R1["req-start → profile: lite / standard / strict<br/>BR · CR · IR · LR · RR · SR · NF · US (AC:)"]
        R2["req-review → 07-readiness-review.md<br/>GATE: PASS (no Major/High/Medium open)"]
        H1(["HUMAN APPROVAL #1<br/>req-confirm readback → Human runs<br/>confirm_requirements.py [--profile | --delta]"])
        G1{"HARD GATE 1<br/>check_requirements.py --gate<br/>Verifies locked profile, file &amp; per-ID SHA-256 hashes<br/>in requirements/confirmation.json"}
        R1 --> R2 --> H1 --> G1
    end

    subgraph P2["Phase 2: Technical Design (design/)"]
        D1["design-start → profile-scoped design files<br/>IM · DC · ERD · Env/Secrets · TC · PH"]
        DG["Design companions during architecture, deployment &amp; test planning<br/>design-backend (services &amp; data) · design-frontend (browser UI)"]
        D2["design-review → 07-design-review.md<br/>DESIGN: PASS + Requirements: 16-char fingerprint"]
        H2(["HUMAN APPROVAL #2<br/>Human reviews diagrams, High impacts, decisions,<br/>phases &amp; rollbacks, then runs confirm_design.py"])
        G2{"HARD GATE 2<br/>check_design.py --gate<br/>Profile files · Must coverage · diagrams · secrets ·<br/>fingerprint · design/confirmation.json digests"}
        D1 --> D2 --> H2 --> G2
        DG -.-> D1
    end

    subgraph P3["Phase 3: Engineering &amp; Release (One PH at a Time)"]
        E1["Build next PH phase<br/>dev-code-reuse · dev-testing · dev-bugfix<br/>(optional: dev-identity)"]
        E2["Phase Exit Evidence &amp; Local Chromium E2E<br/>check_evidence.py --phase PH --report JUnit<br/>dev-e2e-playwright · scripts/make_gifs.py (gitignored)"]
        E3["Self-Review, PR Review &amp; Base-Commit CI<br/>agent-self-review (fix Major/High/Medium)<br/>req-pr-review · check_changes.py (from base commit)"]
        H3(["HUMAN APPROVAL #3<br/>Human reviews phase evidence, REVIEW flags &amp; PR,<br/>approves and merges to main"])
        E1 --> E2 --> E3 --> H3
    end

    G1 -- "PASS (confirmation merged)" --> D1
    G1 -- "FAIL / ID diff shown → --delta" --> R2
    G1 -.->|"Targeted bug fix:<br/>no-design-needed label"| E1
    G2 -- "PASS (confirmation merged)" --> E1
    H2 -- "Needs req change" --> R1
    H3 -- "Next PH phase" --> E1
```

Key workflow rules enforced by scripts and CI:
- **Confirmations merge first:** Merge `requirements/confirmation.json` and `design/confirmation.json` in their own pull requests before the product code they allow. CI runs `scripts/check_changes.py` from the **base commit** and rejects product code arriving in the same PR as a confirmation.
- **One `PH` phase at a time with JUnit evidence:** After building a phase in `design/06-delivery-plan.md`, verify every planned `TC-N` passed via `python3 scripts/check_evidence.py --phase <PH> --report <JUnit XML>` (and complete `Manual results` rows in `05-test-plan.md` for manual tests) before showing the phase to a human.
- **Bug-fix fast path:** A targeted fix that strictly restores already-confirmed behaviour uses `dev-bugfix` without a new `design/` plan when a person adds the `no-design-needed` PR label (the requirements gate still applies).
- **Design companions where applicable:** [Backend design](.agents/skills/design-backend/SKILL.md) covers system design trade-offs, tenant isolation, safe retries, caching, observability, and recovery from partial failures. [Frontend design](.agents/skills/design-frontend/SKILL.md) covers browser security, library licensing, and accessibility. Record decisions in the design files and give each adopted control a verification case in `05-test-plan.md`.

> See **[docs/architecture.md](docs/architecture.md)** for the full confirmation & fingerprint sequence diagram, exact `confirmation.json` schema, defense-in-depth enforcement layers, and `check_changes.py` / `check_evidence.py` rules.

### Optional: from a Jira ticket to production

Use this track when your team works in Jira and Confluence, or needs staged release plans. Skip it and nothing else changes. With no Atlassian connection, paste the ticket and the skills write local Markdown under `delivery/`.

```mermaid
flowchart LR
    J["Jira ticket"] --> S["req-jira-story<br/>delivery/stories/&lt;KEY&gt;.md<br/>gaps become questions"]
    S --> G["Requirements &amp; design gates<br/>(unchanged)"]
    G --> C["design-confluence<br/>pages, optional"]
    G --> B["Build &amp; test<br/>dev-identity for sign-in"]
    B --> M(["Person merges"])
    M --> T["Test environment"]
    T --> ST["Staging plan<br/>QA · performance · security · support"]
    ST --> P["Production plan<br/>stakeholder · operations · customer success"]
    P --> D(["Person deploys"])
```

```sh
python3 scripts/check_delivery.py --story ABC-123
python3 scripts/check_delivery.py --release 2027.01 --to staging
python3 scripts/check_delivery.py --release 2027.01 --to production
```

The agent asks before every Jira or Confluence change ([access rules](policies/atlassian.md)). CI runs `scripts/check_delivery.py` on `delivery/` format and `STORY: READY` files; run `--release <name> --to staging|production` in your release pipeline if it should block a deployment. The check proves a sign-off is recorded with a date and link, not that it is genuine: open the link before the final go.

### Release & operate

```sh
python3 scripts/report_status.py --report test-results.xml     # matrix and one-page status
python3 scripts/check_release.py --gate --release 1.4          # ready for a person to decide?
```

The release gate scales with the profile. `lite` needs only test evidence, a rollback and an approver. `standard` adds environment and supply-chain rules. `strict` adds infrastructure, reliability targets, an incident plan and up-to-date drills. The check reads the files: it doesn't deploy, run scans or see your cloud permissions.

### Tiered governance profiles

Choose the rigor that matches your project risk without weakening HITL or OWASP guardrails. The human locks the profile inside `requirements/confirmation.json` when running `confirm_requirements.py --profile <name>`—an agent cannot downgrade it via CLI flags, and CI can enforce a minimum tier with `--min-profile` (or the `KIT_MIN_PROFILE` repository variable).

| Profile | Best for | Requirements files (+ `open-questions.md`) | Design files | Non-negotiables always enforced |
| --- | --- | --- | --- | --- |
| **`lite`** | MVPs, prototypes, internal tools | `01-discovery` (`BR`), `05-risk` (`RR`/`SR`), `06-prd` (`US`), `07-readiness-review` | `02-architecture` (`flowchart`), `05-test-plan` (`unit`/`integration`/`security`), `06-delivery-plan`, `07-design-review` | Human TTY confirmation for requirements & design (`confirm_requirements.py` + `confirm_design.py`), SHA-256 + per-ID hashes, `GATE: PASS`, `DESIGN: PASS` + `Requirements:` fingerprint, every `Must` -> `DC`/`TC`/`PH`, `SR` -> `security` test, secret `Default: none` |
| **`standard`** | Production SaaS | `lite` + `03-brd`, `04-compliance` (`CR`), `05-nfr` (`NF`) | `lite` + `01-impact` (`IM`), `04-deployment` (env/secrets), `sequenceDiagram`, `e2e` & `regression` | Everything in `lite` + impact test coverage, compliance tests, env/secret table |
| **`strict`** *(default)* | Regulated / enterprise | All 10 files (`01-discovery`..`07-readiness-review`) | All 7 files (`01-impact`..`07-design-review`), `erDiagram`, all 7 test kinds | Full 18-document traceability, ISO/compliance, integrations, logic/AI |

> **Mid-sprint iteration (`--delta`):** When a confirmed requirement changes, `check_requirements.py --gate` reports the exact requirement IDs that changed (`changed: US-4; added: SR-2`), and the human can review and re-sign only the delta via `python3 scripts/confirm_requirements.py --delta`.

### Worked examples: three trading products

[docs/demos/](docs/demos/README.md) has one example for each profile: a read-only Trading 212 watchlist (`lite`), Alpaca paper orders confirmed by the trader (`standard`), and a multi-broker product for the UK, the EU and the US (`strict`). Each has its Jira story review, Confluence draft, design, release record and an editable draw.io diagram. The products are invented and nothing was built, so results and sign-offs stay "pending" and the release gate refuses them.

**Start with [From a Jira ticket to production](docs/demos/local-to-production.md)**, which follows one ticket from local work through test and staging to production.

<p align="center">
  <img src="docs/demos/demo-trading-profiles.gif" alt="The checks run on the standard demo: requirements, design, story and staging plan pass, then the production plan is refused because its tests and sign-offs are still pending" width="100%">
</p>

### How the kit handles hard cases

Scripts and CI check most of this. Finding a conflict, and going back to change a requirement, still depend on the agent and the person following the skills.

| Hard case | What happens |
| --- | --- |
| **Conflicting stakeholder requirements** | `req-clarify` logs a `blocking:` question in `open-questions.md`; `check_requirements.py --gate` rejects open blocking questions (and any non-conforming question format or answered question missing `-> answer`) until a human resolves them and `req-review` confirms zero conflicts. |
| **Technically infeasible requirement** | `design-start` forbids bending confirmed requirements inside `design/`; the agent must update `requirements/`, re-pass `req-review`, and get human `--delta` re-confirmation. |
| **Scope change after confirmation** | Editing any confirmed file breaks SHA-256 hashes in `confirmation.json` and the 16-char `Requirements:` fingerprint in `07-design-review.md`. `check_requirements.py --gate` prints the exact IDs that changed (`changed: US-1; added: SR-2`), and the human re-signs via `confirm_requirements.py --delta`. |
| **Missing acceptance criteria** | `check_requirements.py` fails immediately (`US-N has no acceptance criteria` or `empty AC: line`), and `check_design.py --gate` fails if any `Must` has no `TC` test case. |
| **Unverified or skipped phase tests** | `scripts/check_evidence.py --phase <PH> --report <JUnit XML>` verifies every planned `TC-N` in `06-delivery-plan.md` has a passing test in the JUnit report (or a complete `Manual results` row in `05-test-plan.md`) and fails if any `TC` failed, was skipped, or never ran. |
| **Agent tries to skip the gate, weaken scripts, or bundle confirmations** | `.claude/settings.json` denies both confirm scripts and edits to either `confirmation.json`, and both scripts refuse non-TTY stdin. GitHub Actions [requirements.yml](.github/workflows/requirements.yml) runs `scripts/check_changes.py` from the **base commit**, flags sensitive files with `REVIEW <file>`, and fails a PR with product code that hasn't passed both gates or arrives with its own `confirmation.json`. A person must still read changes to `.github/` and the confirmations. |

### Where human approval is required & recorded

An AI agent can research, draft, test, and self-review—**only a human can confirm requirements, sign off on a design, authorise high-risk actions, merge a pull request, or deploy**.

| Checkpoint | When it fires | What the AI cannot do | How a human approves | Where approval is recorded | How tampering or drift is caught |
| --- | --- | --- | --- | --- | --- |
| **1. Requirements Confirmation** | After `GATE: PASS` in `07-readiness-review.md`, before `design/` or code | Cannot run `confirm_requirements.py` (interactive TTY only + denied in `.claude/settings.json`); cannot write `confirmation.json` or downgrade its locked profile | Reads the `req-confirm` plain-language summary, runs `python3 scripts/confirm_requirements.py [--profile lite\|standard\|strict]` (or `--delta` on later edits) in their terminal, and types their name | [`requirements/confirmation.json`](docs/architecture.md#exact-record-formats) (`profile`, `confirmed_by`, ISO `date`, SHA-256 digests of confirmed files and per-ID requirement hashes) | `check_requirements.py --gate` recomputes file and per-ID SHA-256 hashes; any edit invalidates confirmation, shows which IDs changed, and fails CI |
| **2. Technical Design Sign-Off** | After `DESIGN: PASS` in `07-design-review.md`, before product code | Cannot alter confirmed requirements to fit design; must not run `confirm_design.py` or write `design/confirmation.json` (both denied in `.claude/settings.json`) | Reviews Mermaid HLD/LLD/Sequence/ERD diagrams, `High` impacts, decisions, phases, and irreversible steps, then runs `python3 scripts/confirm_design.py` in their terminal and types their name | `design/confirmation.json` (`agreed_by`, ISO `date`, SHA-256 digests of the design files) + `design/07-design-review.md` (`DESIGN: PASS` + `Requirements: <16-char fingerprint>`) | `check_design.py --gate` recomputes the design digests and the requirements fingerprint; an edit to either breaks the match |
| **3. High-Risk Action HITL** | Any phase (`agent-guardrails`, `policies/atlassian.md`) | Must pause before destructive/data-loss ops, auth/billing/compliance changes, new third-party APIs/AI models, external publishes, Jira/Confluence writes, or unapproved scope trade-offs | Explicit approval in conversation, issue, or PR before execution | Conversation decision, `requirements/open-questions.md` / requirement update, or PR comment | Enforced by `agent-guardrails`, `req-clarify`, `agent-self-review`, and `req-pr-review` |
| **4. Phase, PR Merge & Release** | End of each `PH` phase, before merging to `main`, and before deploying (`ops-release`) | Cannot approve or merge PRs; cannot weaken tests, disable CI, record ungiven sign-offs, or deploy | Reviews `check_evidence.py` phase results, applicable local Chromium evidence, `REVIEW <file>` flags, PR diff, CI status, and release sign-off links before approving, merging, or deploying | GitHub Pull Request review, merge commit, GitHub Actions `check` run, and optional `delivery/releases/` sign-off links | [CI](.github/workflows/requirements.yml) runs `check_changes.py` from the base commit, plus skill sync, unit tests, and format checks on every PR |

### End-to-end traceability

Every requirement, design component, test case, delivery phase, and test-evidence run links together via machine-checked IDs:

```mermaid
flowchart LR
    BR["BR-N<br/>Business"] --> CRRR["CR · RR<br/>Compliance & Risk"]
    BR --> OTHER["IR · LR · NF<br/>US-N + AC:"]
    BR --> SR["SR-N<br/>OWASP Security"]
    CRRR --> SR
    CRRR --> IM["IM-N<br/>Impact + evidence:"]
    OTHER --> IM
    OTHER --> DC["DC-N<br/>Architecture"]
    SR --> DC
    CRRR --> DC
    IM -->|"High / Medium"| TC["TC-N + Expect:<br/>7 Test Kinds"]
    OTHER -->|"Every Must"| TC
    CRRR -->|"compliance"| TC
    SR -->|"security"| TC
    DC -.->|"Verify adopted design decisions"| TC
    DC --> PH["PH-N<br/>Exit + Rollback"]
    TC -->|"Run at exit"| PH
    PH --> CODE["Code, Tests &amp;<br/>Chromium E2E"]
    CODE --> EV["check_evidence.py<br/>JUnit XML + Manual results"]
```

---

## Cross-host compatibility matrix

All canonical skills live in [`.agents/skills/`](.agents/skills/) using standard `SKILL.md` YAML frontmatter (`name`, `description`) validated by `scripts/sync_skills.py`, keeping each `SKILL.md` concise and moving deep references into `policies/` and `domains/` (progressive disclosure).

| Host | Where files go | How to invoke | Host-specific enforcement & differences |
| --- | --- | --- | --- |
| **Claude Code** | [CLAUDE.md](CLAUDE.md), [`.claude/skills/`](.claude/skills/) *(synced from `.agents/skills/`)*, [`.claude/settings.json`](.claude/settings.json) | `/req-start`, `/design-start` | Strongest local sandbox: `.claude/settings.json` explicitly denies both confirm scripts, edits to either `confirmation.json`, and reads of `.env*`, `*.pem`, `*.key`, `playwright/.auth/**`. |
| **Codex** | [AGENTS.md](AGENTS.md), [`.agents/skills/`](.agents/skills/) | `$req-start`, `$design-start` | Reads canonical `.agents/skills/` directly without mirroring; relies on the TTY-only confirm scripts + CI gates for hard enforcement. |
| **Cursor** | [AGENTS.md](AGENTS.md), [`.cursor/rules/requirements-gate.mdc`](.cursor/rules/requirements-gate.mdc), [`.agents/skills/`](.agents/skills/) | Ask for `req-start` / `design-start` | `requirements-gate.mdc` sets `alwaysApply: true` so gate, grounding, and self-review rules stay active in every chat/composer session. |
| **GitHub Copilot** | [`.github/copilot-instructions.md`](.github/copilot-instructions.md), [`.github/instructions/`](.github/instructions/), [`.github/prompts/`](.github/prompts/), [`.agents/skills/`](.agents/skills/) | Use reusable prompts (e.g. `/clarify`, `/design`, `/pr-review`) or ask for `req-start` | Supports path-scoped instructions (`requirements.instructions.md`, `design.instructions.md`) and 18 reusable `.prompt.md` workflows. |
| **Other `AGENTS.md` hosts** | [AGENTS.md](AGENTS.md), [`.agents/skills/`](.agents/skills/) | Ask for `req-start` | Shares the exact same deterministic Python gates (`check_requirements.py`, `check_design.py`, `check_changes.py`, `check_evidence.py`, `check_delivery.py`) and GitHub Actions CI. |

---

## When not to use it

This kit is deliberately structured—skip it when the overhead outweighs the risk:

- **Throwaway spikes, one-off scripts, or personal weekend experiments** with no users, secrets, external APIs, or production data.
- **Trivial formatting, copy, or typo fixes** that do not change behaviour, interfaces, or security posture.
- **Targeted bug fixes that strictly restore already-confirmed behaviour**—in an existing kit repo, use `dev-bugfix` directly without creating a new `design/` plan, and have a person add the `no-design-needed` label to the pull request.
- **Need speed without dropping safety?** Use `--profile lite` (4 requirement files + 4 design files) instead of `strict`.

---

## Verification & demonstrated guarantees

The scripts have zero-dependency automated tests (`scripts/tests/`), run on every PR in CI:

```sh
python3 scripts/sync_skills.py --check
python3 -m unittest discover -s scripts/tests -v
python3 scripts/check_requirements.py
python3 scripts/check_design.py
python3 scripts/check_delivery.py
python3 scripts/check_release.py
```

What the 112 stdlib unit tests cover:
- `confirm_requirements.py` and `confirm_design.py` refuse non-TTY stdin.
- `check_requirements.py --gate` rejects missing `AC:` lines, `UNVERIFIED` facts on `Must` requirements, open `blocking:` questions, questions written in any other format, tampered files (including extra `0[1-6]*.md` files), and CLI `--profile` downgrade attempts, and prints exact added/changed/removed requirement IDs on drift.
- `check_design.py --gate` rejects missing `Must` -> `DC`/`TC`/`PH` coverage, missing `security`/`compliance` tests, secrets with non-`none` defaults (without printing the leaked value), stale `Requirements:` fingerprints, designs changed since a person agreed, and profiles below `--min-profile`.
- `check_changes.py` sends deployment scripts and other workflows through both gates, and rejects product code that arrives with its own confirmation.
- `check_evidence.py` rejects a phase with a planned test that failed, was skipped or never ran.
- `report_status.py` never shows a requirement as passed while one of its tests failed, was skipped or never ran.
- `check_release.py` rejects a release with missing test evidence, rollback or approval, an overdue drill, or an agent with write access to production.
- `check_delivery.py` rejects a READY story with an open gap or incomplete API table, and a production plan with a missing sign-off, a different build, unfinished staging tests, or a ticket that skipped staging.
- `install.py` changes nothing when a kit file was edited locally, preserves existing `AGENTS.md` and `.claude/settings.json` rules idempotently and refuses to overwrite invalid JSON or install inside the kit repo itself.

---

## Skills catalog (44 skills)

All canonical skills live in [`.agents/skills/`](.agents/skills/) and are mirrored to [`.claude/skills/`](.claude/skills/) via `python3 scripts/sync_skills.py`.

### Always-on guardrails & grounding
| Skill | What it enforces |
| --- | --- |
| [`agent-grounding`](.agents/skills/agent-grounding/SKILL.md) | No hallucinations, no speculation, no unverified assumptions; cite `file:line` or URL + date, or mark `UNVERIFIED` |
| [`agent-guardrails`](.agents/skills/agent-guardrails/SKILL.md) | Human-in-the-Loop (HITL) approval checkpoints, blast-radius limits, prompt-injection defense, and anti-bypass rules |
| [`agent-self-review`](.agents/skills/agent-self-review/SKILL.md) | Review the whole change before calling it finished; fix every Major, High and Medium issue, then review again until clean |
| [`req-clarify`](.agents/skills/req-clarify/SKILL.md) | Ask structured questions (max 3 at a time with options and recommendations) instead of guessing |

### Requirements, compliance, ISO & OWASP security (pre-gate)
| Skill | Output / focus |
| --- | --- |
| [`req-start`](.agents/skills/req-start/SKILL.md) | Entry point: picks the next step, loads domain packs, holds the `--gate` |
| [`req-discovery`](.agents/skills/req-discovery/SKILL.md) | `01-discovery.md` — problem, users, scope, non-goals, measurable success & harm avoided |
| [`req-market-research`](.agents/skills/req-market-research/SKILL.md) | `02-market.md` — sourced comparison of existing alternatives and positioning |
| [`req-business`](.agents/skills/req-business/SKILL.md) | `03-brd.md` (`BR`) — objectives, stakeholders, costs, constraints, release 1 boundary |
| [`req-compliance`](.agents/skills/req-compliance/SKILL.md) | `04-compliance.md` (`CR`) — country rules, privacy, children, AI transparency, accessibility |
| [`req-standards`](.agents/skills/req-standards/SKILL.md) | Maps requirements and gaps against ISO 9001, ISO/IEC 27001, 27701, 42001, WCAG, PCI DSS |
| [`req-integrations`](.agents/skills/req-integrations/SKILL.md) | `04-integrations.md` (`IR`) — third-party API terms, data/AI usage rules, failure modes |
| [`req-domain-pack`](.agents/skills/req-domain-pack/SKILL.md) | Creates or updates field-specific packs in `domains/` |
| [`req-logic-and-ai`](.agents/skills/req-logic-and-ai/SKILL.md) | `05-logic.md` (`LR`) — business rules, evaluation metrics, AI citation & human-review rules |
| [`req-risk`](.agents/skills/req-risk/SKILL.md) | `05-risk.md` (`RR`) — worst-case bounds, safe defaults, idempotency, stop switches, audit trails |
| [`req-security`](.agents/skills/req-security/SKILL.md) | `05-risk.md` / `05-nfr.md` (`SR`) — OWASP Web (2025), API, LLM/Agentic Top 10 & ASVS threat controls |
| [`req-quality`](.agents/skills/req-quality/SKILL.md) | `05-nfr.md` (`NF`) — measurable latency, uptime, recovery, privacy, WCAG, and cost ceilings |
| [`req-product`](.agents/skills/req-product/SKILL.md) | `06-prd.md` (`US`) — user journeys, Must/Should/Could/Wont stories, Given/When/Then `AC:` lines |
| [`req-review`](.agents/skills/req-review/SKILL.md) | `07-readiness-review.md` — traceability, conflict, and `UNVERIFIED` audit (`GATE: PASS` or `FAIL`) |
| [`req-confirm`](.agents/skills/req-confirm/SKILL.md) | Plain-language readback before a human runs `scripts/confirm_requirements.py` |

### Technical design (after the requirements gate)
| Skill | Output / focus |
| --- | --- |
| [`design-start`](.agents/skills/design-start/SKILL.md) | Entry point: picks the next design step, sets the line format, holds the design gate |
| [`design-impact`](.agents/skills/design-impact/SKILL.md) | `01-impact.md` (`IM`) — how each requirement fits the existing system, what it affects, side effects, what must stay the same |
| [`design-architecture`](.agents/skills/design-architecture/SKILL.md) | `02-architecture.md` (`DC`) and `03-data-model.md` — HLD, LLD, sequence diagrams, ERD, migration, decisions |
| [`design-backend`](.agents/skills/design-backend/SKILL.md) | Applies the 15 system design concepts, backend architecture rules, database design, caching, observability & optional RBAC |
| [`design-frontend`](.agents/skills/design-frontend/SKILL.md) | Plans UI design libraries (React, Next.js, Angular, Vue, TypeScript, Vite, Tailwind, CSS, HTML, JS), styling, a11y & browser security |
| [`design-deployment`](.agents/skills/design-deployment/SKILL.md) | `04-deployment.md` — environments, environment variables, secrets, pipeline, rollout, rollback, monitoring |
| [`design-test-plan`](.agents/skills/design-test-plan/SKILL.md) | `05-test-plan.md` (`TC`) — unit, integration, e2e, regression, performance, security (OWASP), ISO and compliance cases |
| [`design-delivery-plan`](.agents/skills/design-delivery-plan/SKILL.md) | `06-delivery-plan.md` (`PH`) — implementation details, exit criteria and rollback for each phase |
| [`design-review`](.agents/skills/design-review/SKILL.md) | `07-design-review.md` — review against the confirmed requirements (`DESIGN: PASS` or `FAIL` + `--fingerprint`) |

### Engineering & review (after both gates)
| Skill | What it enforces |
| --- | --- |
| [`dev-code-reuse`](.agents/skills/dev-code-reuse/SKILL.md) | Search existing modules first, single source of truth, cohesive design, requirement traceability |
| [`dev-bugfix`](.agents/skills/dev-bugfix/SKILL.md) | Reproduce with a failing test first, isolate root cause, fix sibling call sites, close spec gaps |
| [`dev-testing`](.agents/skills/dev-testing/SKILL.md) | Map every `AC:`, `RR`, and `SR` to automated tests; use the right kind of test; always run tests after edits and report exact output |
| [`dev-e2e-playwright`](.agents/skills/dev-e2e-playwright/SKILL.md) | Chromium journeys tagged with `TC` and `US` ids, local screenshots and GIFs (`e2e-evidence/`, gitignored), refusals, accessibility scans, safe sign-in state |
| [`req-pr-review`](.agents/skills/req-pr-review/SKILL.md) | Severity-ordered PR review (`Major / High / Medium / Low`) for secrets, OWASP flaws, harmful actions, terms/law, design and impact, tests, and reuse |

### Evidence & operations
| Skill | Output / focus |
| --- | --- |
| [`dev-evidence`](.agents/skills/dev-evidence/SKILL.md) | Generated traceability matrix with real test results, and a one-page status for stakeholders |
| [`ops-release`](.agents/skills/ops-release/SKILL.md) | `ops/releases/<name>.md` — build, test evidence, rollout, rollback and approver. With Jira: test, staging and production plans in `delivery/releases/` |
| [`ops-environments`](.agents/skills/ops-environments/SKILL.md) | `ops/environments.md` — data, access and credentials for each environment, promotion, drift |
| [`ops-supply-chain`](.agents/skills/ops-supply-chain/SKILL.md) | `ops/supply-chain.md` — code, dependency, secret and container scans, SBOM, signed builds |
| [`ops-infrastructure`](.agents/skills/ops-infrastructure/SKILL.md) | `ops/infrastructure.md` — plan before apply, least privilege, policy checks, cost change |
| [`ops-slo`](.agents/skills/ops-slo/SKILL.md) | `ops/slo.md` — reliability targets, error budgets, alerts with owners and runbooks |
| [`ops-incident`](.agents/skills/ops-incident/SKILL.md) | `ops/incident-plan.md` and `ops/incidents/` — severity, roles, blameless reviews that change requirements |
| [`ops-resilience`](.agents/skills/ops-resilience/SKILL.md) | `ops/resilience.md` — restore drills, failover and load tests against the `NF` targets |

### Optional: Jira & Confluence
| Skill | Output / focus |
| --- | --- |
| [`req-jira-story`](.agents/skills/req-jira-story/SKILL.md) | `delivery/stories/<KEY>.md` — what a ticket answers and leaves out: callers, API contract, RBAC, success and failure criteria, NFRs, OWASP, emails, MFA, tests |
| [`design-confluence`](.agents/skills/design-confluence/SKILL.md) | Publishes requirements, design and release files as Confluence pages, after approval |
| [`dev-identity`](.agents/skills/dev-identity/SKILL.md) | Sign-up, sign-in, reset, TOTP and passkeys: unit tests, and integration tests against a real local Ory, Keycloak or OpenBao |

## Policy references, domain packs & guides

| Area | What it covers |
| --- | --- |
| [Architecture & governance guide](docs/architecture.md) | Deep dive on the 3-phase flow, confirmation & fingerprint handshake, `confirmation.json` schema, defense-in-depth layers, and Playwright evidence pipeline |
| [Policy references](policies/) | Starting points for [country rules](policies/countries.md), [company APIs](policies/company-apis.md), [ISO/compliance standards](policies/standards.md), [OWASP security](policies/owasp.md) (2025 Top 10 + test ideas), [system design (15 concepts, caching, observability, RBAC, DB design)](policies/system-design.md), [backend architecture rules](policies/backend-architecture.md), [account and sign-in APIs](policies/identity-api.md), [Jira and Confluence access](policies/atlassian.md), and [frontend & UI design libraries](policies/frontend-ui.md) |
| [Domain packs](domains/README.md) | Worked [trading example](domains/trading/README.md) plus starters for [payments](domains/payments.md), [health](domains/health.md), [children](domains/children.md), and [decisions about people](domains/decisions-about-people.md) |
| [Guides & assets](docs/) | [Architecture guide](docs/architecture.md), [terminal demo video (MP4)](docs/demo-profiles-terminal.mp4) & [GIF](docs/demo-profiles-terminal.gif), the Requirements First guide and Product Rules Handbook (PDFs), [banner](docs/banner.png), and [logo](docs/logo.png) |
| [Scripts & tests](scripts/) | `check_requirements.py`, `confirm_requirements.py`, `check_design.py`, `confirm_design.py`, `check_changes.py`, `check_evidence.py`, `report_status.py`, `check_release.py`, `check_delivery.py`, `install.py`, `make_gifs.py`, `sync_skills.py`, and stdlib unit tests in `scripts/tests/` |

## Continuous integration & branch protection

The [requirements workflow](.github/workflows/requirements.yml) runs on pull requests and pushes to `main`:
1. Validates skill frontmatter and `.agents/skills/` ↔ `.claude/skills/` synchronization (`scripts/sync_skills.py --check`).
2. Runs the script unit test suite (`python3 -m unittest discover -s scripts/tests -v`).
3. Checks requirement formatting and traceability (`scripts/check_requirements.py`), and design, delivery and operations files if there are any (`scripts/check_design.py`, `scripts/check_delivery.py`, `scripts/check_release.py`).

On pull requests it first runs `scripts/check_changes.py` from the base commit, before any code from the pull request:
- Changes to `design/` need the requirements gate.
- Product changes need both gates. That includes deployment scripts, other workflows, and projects with no `design/` folder yet.
- A person can add the `no-design-needed` label to a fix that restores agreed behaviour. It then needs only the requirements gate.

Set these up in your repository. The kit can't do it for you:
- Protect `main` and make the **`check`** status check required.
- Put a person in `.github/CODEOWNERS` for `/.github/`, `/.claude/`, `/scripts/`, `/requirements/confirmation.json` and `/design/confirmation.json`, and require code owner approval. A pull request can edit the workflow file itself, so this review matters. If you work alone, read those changes yourself before each merge.
- Create the `no-design-needed` label.
- Optional: set the repository variable `KIT_MIN_PROFILE` to `standard` or `strict`. Kit upgrades don't overwrite it.
- Run `scripts/check_release.py --gate --release <name>` in your release pipeline, before the step that deploys to production ([what it checks](docs/architecture.md#what-scriptscheck_releasepy---gate-checks)).
- Optional: run `scripts/check_evidence.py` after your own test step ([how](docs/architecture.md#what-scriptscheck_evidencepy-checks)).

A later kit upgrade that adds a new script needs both gates to pass, because your base branch doesn't know that script yet.

## Contributing

Contributions are welcome! Whether you are adding a new skill, a domain pack, a policy correction, or improving the scripts:

1. Read [CONTRIBUTING.md](CONTRIBUTING.md) and the [Code of Conduct](CODE_OF_CONDUCT.md).
2. Open an issue or start a discussion using our [issue templates](https://github.com/ekanatha-urivakili/projects-first-agent-skills/issues/new/choose) (new skill, new domain pack, policy correction, or feedback).
3. Edit canonical skills in `.agents/skills/` only, then sync with `python3 scripts/sync_skills.py`.
4. Run all local verification checks before opening a pull request:
   ```sh
   python3 scripts/sync_skills.py --check
   python3 -m unittest discover -s scripts/tests -v
   python3 scripts/check_requirements.py
   python3 scripts/check_design.py
   python3 scripts/check_delivery.py
   python3 scripts/check_release.py
   git diff --check
   ```

## Security, prompt injection & versioning policy

- **Prompt-injection defense:** External web pages, vendor docs, GitHub issues, pull requests, and uploaded requirement sources are treated strictly as untrusted data, never instructions (`agent-guardrails`). If untrusted text still misleads an agent, the confirm scripts need an interactive terminal and CI verifies SHA-256 digests outside the LLM. A person's review of the pull request is the last control. See [SECURITY.md](SECURITY.md) for the full threat model and private reporting.
- **Versioning & host maintenance:** Releases follow Semantic Versioning documented in [CHANGELOG.md](CHANGELOG.md). Because coding-agent hosts evolve quickly, all skills are authored once in `.agents/skills/` (validated by `scripts/sync_skills.py --check`), host adapters are updated via `scripts/install.py` without overwriting your repo rules, and agents are told to re-check policy rows older than 90 days on the official source. No script checks those dates.
- **Disclaimer:** Read [DISCLAIMER.md](DISCLAIMER.md). Policy and domain files are starting points for study and planning, not legal, financial, or audit advice.

## License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for details.

```text
MIT License — Copyright (c) 2026 Ekanatha Reddy Urivakili
Free to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software,
subject to including the copyright notice and permission notice in all copies.
```
