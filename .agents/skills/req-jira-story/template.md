# Jira story review

Jira: ABC-123
Read on: <fill: YYYY-MM-DD>
Ticket last updated: <fill: date and time shown in Jira>
Requirements: <fill: US-1, SR-1, NF-1>

## Topics
Status: `Covered` (with a source), `Gap` (with a question id), `Planned` (tests, design and subtasks only) or `N/A` (with a reason).

- [business-goal] Gap: <fill: who needs this, and what changes for the business when it works> (question: Q-1)
- [consumers] Gap: <fill: which apps, teams and people call these APIs> (question: Q-1)
- [third-parties] Gap: <fill: whether outside companies call them, how they sign in and what they may see> (question: Q-1)
- [endpoints] Gap: <fill: every method and path, in the API table below> (question: Q-1)
- [headers] Gap: <fill: required request and response headers> (question: Q-1)
- [request-body] Gap: <fill: fields, types, limits and which are required> (question: Q-1)
- [response-body] Gap: <fill: fields returned, and fields never returned> (question: Q-1)
- [status-codes] Gap: <fill: success and error codes, and the error format> (question: Q-1)
- [roles] Gap: <fill: which role may do what (RBAC), and who assigns roles> (question: Q-1)
- [acceptance-success] Gap: <fill: Given / When / Then for each path that works> (question: Q-1)
- [acceptance-failure] Gap: <fill: Given / When / Then for wrong, expired, repeated and refused> (question: Q-1)
- [functional] Gap: <fill: the rules, such as password policy, link life and lockout> (question: Q-1)
- [non-functional] Gap: <fill: speed, load, uptime and recovery, with numbers> (question: Q-1)
- [security] Gap: <fill: the OWASP items that apply, and the limits against abuse> (question: Q-1)
- [personal-data] Gap: <fill: what is stored, where, for how long, and the legal basis> (question: Q-1)
- [notifications] Gap: <fill: which emails are sent, when, by whom and in which languages> (question: Q-1)
- [mfa] Gap: <fill: TOTP, passkeys and recovery: required, optional or not in this release> (question: Q-1)
- [identity-provider] Gap: <fill: built here or Ory, Keycloak or another, and where secrets live> (question: Q-1)
- [test-cases] Gap: <fill: unit, integration and end-to-end cases, or Planned with design-test-plan> (question: Q-1)
- [design-docs] Gap: <fill: Confluence page, or Planned with design-start> (question: Q-1)
- [subtasks] Gap: <fill: optional: the split, or Planned with design-delivery-plan> (question: Q-1)

## API table
One row per method and path. Write `none` when a cell has nothing.

| Endpoint | Caller | Auth and role | Headers | Request body | Success | Errors |
|---|---|---|---|---|---|---|
| <fill: POST /v1/signup> | <fill: caller> | <fill: public, or role> | <fill: headers> | <fill: fields and limits> | <fill: code and body> | <fill: codes and when> |

## Proposed changes to the ticket
Nothing here is written to Jira until a person approves it.

| Change | Text | Approved by |
|---|---|---|
| <fill: comment, field or subtask> | <fill: exact text> | <fill: name, or not approved> |

## Verdict
STORY: NOT READY
