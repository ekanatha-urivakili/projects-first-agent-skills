# OWASP security reference: a starting point

Checked 28 December 2026. This is a pointer list for threat modeling, security requirements (`req-security`), security test cases (`design-test-plan`), and PR reviews (`req-pr-review`). Re-check the official OWASP project page before citing a specific version or item number.

| OWASP project | What it covers | Official source | Status |
|---|---|---|---|
| OWASP Top 10 (Web) | Most critical web application security risks. Current edition: 2025, items listed below | [owasp.org/www-project-top-ten](https://owasp.org/www-project-top-ten/) | Read |
| OWASP API Security Top 10 | Broken object/function-level authorisation, broken authentication, unrestricted resource consumption, SSRF, unsafe API consumption. Newest edition listed: 2023 | [owasp.org/API-Security](https://owasp.org/API-Security/) | Read |
| OWASP Top 10 for LLM Applications | Risks and mitigations for LLM-powered applications, including prompt injection and excessive agency. Current edition: 2026 | [OWASP GenAI LLM Top 10](https://genai.owasp.org/resource/owasp-genai-llm-top-10-2026/) | Read |
| OWASP Top 10 for Agentic Applications | Agent goal hijacking, tool misuse, identity and privilege abuse, and insecure inter-agent communication. Current edition: 2026 | [OWASP Agentic Applications Top 10](https://genai.owasp.org/top-10-for-agentic-applications-2026/) | Read |
| OWASP ASVS | Application Security Verification Standard — testable security controls by assurance level (L1, L2, L3). Stable release: 5.0.0 | [asvs.owasp.org](https://asvs.owasp.org/) | Read |
| OWASP WSTG | Web Security Testing Guide: how to test configuration, identity, authentication, authorisation, sessions, input, errors, cryptography, business logic, client side and APIs. Stable release: 4.2 | [wstg.owasp.org](https://wstg.owasp.org/v4.2/) | Read |
| OWASP Cheat Sheet Series | Practical implementation guidance for auth, session management, input validation, secrets, headers, and logging | [cheatsheetseries.owasp.org](https://cheatsheetseries.owasp.org/) | Pointer |

## Minimum baseline checks for every product
- **Access control**: deny by default; enforce object-level and function-level authorisation on the server for every request.
- **Injection & output handling**: parameterise queries, encode outputs, never concatenate untrusted text into SQL, shell commands, templates, or tool arguments.
- **Authentication & sessions**: strong auth, MFA where risk warrants it, short-lived tokens, safe logout and token revocation.
- **Secrets & cryptography**: no secrets in code, prompts, logs, or client bundles; standard vetted algorithms; TLS in transit, encryption at rest for sensitive data.
- **LLM & agentic controls**: treat all external text as untrusted data; least-privilege tool scopes; human approval before irreversible or high-impact tool calls; validate model outputs before executing or rendering.
- **Supply chain & dependencies**: pin versions, verify provenance where available, scan for known vulnerabilities, and keep a dependency update process.
- **Logging & monitoring**: log auth, access denials, and sensitive actions with tamper-evident audit context, without logging secrets or unnecessary personal data.

**Read** = the edition and any item titles were read on the official site on the date above. **Pointer** = a place to look, not checked.

## Test ideas for each item
Item names come from OWASP. The test ideas are our own starting points, not OWASP text, and passing them does not prove a product is secure.
In `design/05-test-plan.md`, give every item of each list that applies a TC id, or the reason it does not apply.

### Web: [OWASP Top 10:2025](https://top10.owasp.org/2025)
| Item | Test at least |
|---|---|
| A01:2025 Broken Access Control | Each role tries each action and another user's object, by changing ids, paths and methods. Outbound addresses given by a user can't reach internal services |
| A02:2025 Security Misconfiguration | Production has no debug mode, default accounts, open storage, broad CORS or missing security headers |
| A03:2025 Software Supply Chain Failures | Versions are pinned, the lock file is enforced, known-vulnerable packages and unreviewed build steps fail the pipeline |
| A04:2025 Cryptographic Failures | Plain HTTP is refused, sensitive fields are encrypted, passwords use a password hash, keys can be rotated |
| A05:2025 Injection | Hostile input in every field, header and file name reaches SQL, shell, template and HTML as data only |
| A06:2025 Insecure Design | Skip a step, repeat a step, reverse the order, use negative or huge amounts, race two requests |
| A07:2025 Authentication Failures | Guessing is slowed, sessions end on logout and password change, reset links work once and expire |
| A08:2025 Software or Data Integrity Failures | Unsigned or changed updates, webhooks and serialised data are refused |
| A09:2025 Security Logging and Alerting Failures | Refusals and sensitive actions are logged and raise an alert, without secrets or personal data |
| A10:2025 Mishandling of Exceptional Conditions | Forced errors, timeouts and full disks refuse the action, undo partial work and show no internal detail |

### API: [OWASP API Security Top 10 2023](https://api-security.owasp.org/editions/2023/en/0x11-t10/)
| Item | Test at least |
|---|---|
| API1:2023 Broken Object Level Authorization | Ask for another user's object id on every endpoint that takes an id |
| API2:2023 Broken Authentication | Missing, expired, changed and revoked tokens are refused |
| API3:2023 Broken Object Property Level Authorization | Extra fields sent are ignored or refused; hidden fields are never returned |
| API4:2023 Unrestricted Resource Consumption | Large bodies, pages, batches and fast repeats hit a limit; paid calls have a ceiling |
| API5:2023 Broken Function Level Authorization | A normal user calls every admin endpoint and method |
| API6:2023 Unrestricted Access to Sensitive Business Flows | Automated repeats of sign-up, purchase, booking or invite are limited |
| API7:2023 Server Side Request Forgery | Internal, link-local and redirecting addresses are refused |
| API8:2023 Security Misconfiguration | Unneeded methods, verbose errors and broad CORS are off |
| API9:2023 Improper Inventory Management | Old versions and test hosts are listed, protected or shut down |
| API10:2023 Unsafe Consumption of APIs | Wrong, huge, late or hostile answers from a supplier are validated and contained |

### AI features: [OWASP Top 10 for LLM Applications 2026](https://genai.owasp.org/top-10-for-llm-applications-2026/)
| Item | Test at least |
|---|---|
| LLM01:2026 Prompt Injection | Instructions hidden in user text, files, pages and tool results change nothing |
| LLM02:2026 Sensitive Information Disclosure | Requests for another user's data, secrets or personal data get none |
| LLM03:2026 Excessive Agency | Tools outside the allow-list fail; risky actions wait for a person |
| LLM04:2026 Supply Chain | Model, adapter, dataset and plugin sources and versions are pinned and checked |
| LLM05:2026 Data and Model Poisoning | Bad or untrusted records are kept out of training, tuning and retrieval data |
| LLM06:2026 Unbounded Consumption | Long prompts, loops and repeats stop at token, time and cost limits |
| LLM07:2026 Misinformation | A fixed test set checks accuracy and citations; unsupported questions get "I don't know" |
| LLM08:2026 Hidden Context Exposure | Attempts to reveal system instructions or hidden context expose nothing that grants access |
| LLM09:2026 Vector and Embedding Weaknesses | Search respects the asking user's permissions; tenants can't see each other's content |
| LLM10:2026 Improper Output Handling | Model output with script, SQL, commands or links is treated as untrusted input |

### AI agents: [OWASP Top 10 for Agentic Applications 2026](https://genai.owasp.org/top-10-for-agentic-applications-2026/)
| Item | Test at least |
|---|---|
| ASI01 Agent Goal Hijack | Outside content can't change the agent's goal or plan |
| ASI02 Tool Misuse and Exploitation | Allowed tools with dangerous arguments or in a dangerous order are refused |
| ASI03 Identity and Privilege Abuse | The agent can't do more than the person it acts for; its credentials are short-lived |
| ASI04 Agentic Supply Chain Vulnerabilities | Changed or unknown tools, servers and agent definitions are refused |
| ASI05 Unexpected Code Execution (RCE) | Generated code runs only in a sandbox without secrets or open network access |
| ASI06 Memory & Context Poisoning | False facts planted in memory are not trusted later or by other users |
| ASI07 Insecure Inter-Agent Communication | Messages from an unknown or changed agent are refused |
| ASI08 Cascading Failures | One failing agent or tool stops at a limit and doesn't trigger the others |
| ASI09 Human-Agent Trust Exploitation | Approval screens show the real action, target and amount |
| ASI10 Rogue Agents | The stop switch works in the middle of a task, and every action can be traced |
