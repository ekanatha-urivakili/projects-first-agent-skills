# Standards mapping

Checked 28 December 2026. Using this kit does not make anyone certified, compliant or approved.
A certificate needs an audit by an accredited body. The mapping is our own reading by topic: check it against the standard itself.

| Standard | Current edition | What it is about |
|---|---|---|
| ISO 9001 (the certifiable one in the ISO 9000 family) | [2026, 6th edition, 16 Sep 2026](https://www.iso.org/standard/9001) | Quality management |
| ISO/IEC 27001 | [2022, 3rd edition, plus Amendment 1:2024](https://www.iso.org/standard/27001) | Information security management |
| ISO/IEC 27701 | [2025](https://www.iso.org/standard/27701) | Privacy information management |
| ISO/IEC 42001 | [2023](https://www.iso.org/standard/42001) | AI management |
| ISO 22301 | [2019, plus Amendment 1:2024](https://www.iso.org/standard/22301); a new edition is being drafted | Business continuity |
| ISO/IEC 25010 | [2023](https://iso.org/standard/78176.html) | A list of software quality topics, useful for req-quality |
| PCI DSS | 4.0.1, see `domains/payments.md` | Card data |
| WCAG | Pointer: w3.org/WAI | Accessible web and apps |
| OWASP (Web, API, LLM and Agentic Top 10, ASVS) | Pointer: see `policies/owasp.md` | Application, API, and AI security controls |

Many older guides still describe ISO 9001:2015. One guide gives 30 September 2029 as the end of the move to 2026 ([third party](https://www.iso-9001-checklist.co.uk/iso-9001-2026-revision.htm)); confirm with your certification body.

## Where the kit helps, and what is still missing
| Topic | In the kit | You still need |
|---|---|---|
| ISO 9001: customer requirements and review | Discovery, PRD, readiness review, confirmation | Real customer feedback and records |
| ISO 9001: risk and change | Risk skill, re-confirmation after any change | A named owner and regular reviews |
| ISO 9001: documented information | Files in Git with history | Retention and access rules |
| ISO 27001: risk assessment | Risk skill, worst outcomes listed | A security risk register and Statement of Applicability |
| ISO 27001: access and secrets | No keys in the repository, least permission | Key vault, access reviews, leaver process |
| ISO 27001: suppliers | API policy checks | Contracts and supplier reviews |
| ISO 27001: secure development | PR review skill and CI checks | Security testing, incident process |
| ISO 42001: AI risk and oversight | Person confirms, person approves risky actions, AI output labelled | AI impact assessment, monitoring |

## Regulators
Regulator topics live in the domain packs. For the UK's FCA see `domains/trading/README.md`.

## Test and evidence ideas
Topics are our own reading, without clause numbers: check the standard you bought and record the clause yourself.
Use them for the `compliance` lines in `design/05-test-plan.md`. They help you prepare evidence. They don't make anyone certified or compliant.

| Standard | Topic | Test or check | Evidence to keep |
|---|---|---|---|
| ISO 9001 | Requirements are met | Every Must traces to a passed test before release | Trace table, test report, person's acceptance |
| ISO 9001 | Changes are controlled | A change to a confirmed requirement can't be merged without a new confirmation | Failed and passed gate runs, pull request |
| ISO 9001 | Problems are corrected | A sample of defects each has a cause, a fix and a regression test | Issue, commit, test |
| ISO/IEC 27001 | Access | Role and object matrix passes; a leaver's access stops working | Test report, access review |
| ISO/IEC 27001 | Secrets and encryption | Secret scan is clean; a key is rotated without downtime | Scan report, rotation record |
| ISO/IEC 27001 | Logging and monitoring | A refused sign-in and an admin action appear in the log and raise the alert | Log sample without personal data, alert |
| ISO/IEC 27001 | Vulnerabilities | Dependency and application scans run; findings have an owner and date | Scan reports, exceptions a person approved |
| ISO/IEC 27001 | Suppliers | Each supplier in use has a reviewed contract and security terms | Review record and date |
| ISO/IEC 27701 | People's rights | Export, correct and delete one test person's data in every store, including backups by policy | Test report, retention table |
| ISO/IEC 27701 | Purpose and consent | Data isn't collected or shared before consent where consent is the basis; withdrawal works | Test report, consent record |
| ISO/IEC 42001 | Oversight | A risky AI action waits for a person, who can refuse or stop it | Test report, approval log |
| ISO/IEC 42001 | Performance and change | A fixed evaluation set meets its pass mark; a model change runs it again | Evaluation report with model version |
| ISO 22301 | Recovery | Restore from backup in a rehearsal within the recovery time and data loss in the NF lines | Rehearsal record with times |
| ISO/IEC 25010 | Quality topics | Each topic that matters has an NF line and a test | Trace table |
| PCI DSS | Card data | Card numbers never reach our logs, database or test data, if the design keeps card data out | Scan and test report |
| WCAG | Accessible use | Automated scan, keyboard-only use and a screen reader on each main journey | Scan report, manual check notes |
