# Jira story review

A worked example with an invented ticket, shown before any question is answered.
Ticket text: "Create an API for onboarding users into the platform: signup, login, forgot password, reset password, etc. Existing roles are Admin and Member. Emails go through our mail service. AC: a new user can sign up and log in."

Jira: ONB-42
Read on: 2026-12-29
Ticket last updated: 2026-12-28 16:10
Requirements: none yet

## Topics
- [business-goal] Gap: what changes for the business, and how it is measured (question: Q-1)
- [consumers] Gap: web, mobile, internal services or partners? (question: Q-2)
- [third-parties] Gap: do outside companies call these APIs, and with which limits? (question: Q-2)
- [endpoints] Gap: four are named. "etc." may mean verify email, refresh, logout, change password, MFA (question: Q-3)
- [headers] Gap: bearer token or cookie, correlation ID, idempotency key on signup (question: Q-4)
- [request-body] Gap: which fields are asked at signup, and which are required (question: Q-5)
- [response-body] Gap: does signup return a session, or must the email be verified first? (question: Q-5)
- [status-codes] Gap: proposed codes are in the table and need a yes (question: Q-4)
- [roles] Gap: Admin and Member exist, but who makes the first Admin and who changes roles? (question: Q-6)
- [acceptance-success] Gap: sign up and log in are covered, forgot and reset are not (question: Q-7)
- [acceptance-failure] Gap: nothing for a wrong password, existing email, expired or reused link, too many tries (question: Q-7)
- [functional] Gap: password policy, link life, session life, lockout (question: Q-8)
- [non-functional] Gap: sign-ins at peak, response time, uptime (question: Q-9)
- [security] Gap: no limits on guessing or account discovery; proposed OWASP items are API1 to API6, A01, A04, A07, A09 (question: Q-8)
- [personal-data] Gap: countries served, how long unverified accounts are kept, deletion (question: Q-10)
- [notifications] Gap: the sender is known, but not which emails, languages, or what happens if one fails (question: Q-11)
- [mfa] Gap: TOTP, passkeys, both, or not in this release? Who resets a lost factor? (question: Q-12)
- [identity-provider] Gap: build here, or use Ory or Keycloak? Where do secrets live? (question: Q-12)
- [test-cases] Planned: design-test-plan, starting from policies/identity-api.md
- [design-docs] Planned: design-start, then design-confluence if the team wants pages
- [subtasks] Planned: one for each delivery phase, after the design

## API table
| Endpoint | Caller | Auth and role | Headers | Request body | Success | Errors |
|---|---|---|---|---|---|---|
| POST /v1/signup | open: Q-2 | public | Content-Type | open: Q-5 | 202, same answer if the email exists | 422 bad input, 429 too many |
| POST /v1/login | open: Q-2 | public | Content-Type | email, password | 200 | 401 same text for every cause, 429 |
| POST /v1/forgot-password | open: Q-2 | public | Content-Type | email | 202, same answer for every email | 422, 429 |
| POST /v1/reset-password | open: Q-2 | public with token | Content-Type | token, new password | 204, no automatic sign-in | 400 expired or used token, 422 refused password |

## Proposed changes to the ticket
| Change | Text | Approved by |
|---|---|---|
| Comment | The first three questions, Q-1 to Q-3, with a recommended answer for each | not approved |

## Verdict
STORY: NOT READY
