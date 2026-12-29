# Accounts and sign-in APIs: what to settle and what to test

Checked 29 December 2026. Starting point for `req-jira-story`, `req-security`, `design-test-plan` and `dev-identity`. **Read** sources are listed at the end. Everything without a source link is our own guidance. Paths are examples: use the project's style.

## Endpoints
Common request headers: `Content-Type: application/json`, `Accept`, a correlation ID, and `Idempotency-Key` where a repeat could do the action twice. Signed-in calls add `Authorization` or a secure session cookie with protection against cross-site requests. Responses with account data or tokens use `Cache-Control: no-store`.

| Endpoint (example) | Caller | Request | Success | Errors, and tests that must refuse |
|---|---|---|---|---|
| `POST /v1/signup` | Public | Email, password or passkey, accepted terms version | 202, same answer if the account exists | 400 or 422 bad input; 429. Existing email gives no hint; a role sent in the body is ignored or refused |
| `POST /v1/email/verify` | Public with token | Token | 200 or 204 | 400 for expired, used or changed token |
| `POST /v1/login` | Public | Identifier, password | 200 with session, or "second factor needed" | 401, same text for unknown user, wrong password and locked account; 429 |
| `POST /v1/login/mfa` | Half signed in | Code, or passkey response | 200 with session | 401 for a wrong, old or reused code; 429 |
| `POST /v1/token/refresh` | Signed in | Refresh token | 200 with new tokens | 401. Reuse of an old refresh token ends that session family |
| `POST /v1/logout` | Signed in | None | 204 | The old session and refresh token no longer work |
| `POST /v1/forgot-password` | Public | Email | 202, same answer and similar time for every email | 429. No link built from the `Host` header |
| `POST /v1/reset-password` | Public with token | Token, new password | 204, no automatic sign-in | 400 for expired, used or changed token; 422 for a refused password |
| `POST /v1/password` | Signed in | Current and new password | 204 | 401 wrong current password; other sessions are ended |
| `POST /v1/mfa/totp`, `/confirm` | Signed in, checked again | Then a first code | 200 with the seed once; 200 with recovery codes once | 401; the seed is never shown again |
| `POST /v1/passkeys/options`, `/v1/passkeys` | Signed in, checked again | WebAuthn response | 200; 201 | 400 for wrong or reused challenge, wrong origin or RP ID, missing user verification |
| `GET`, `PATCH`, `DELETE /v1/users/{id}` | The user, or a named role | Fields that may change | 200, 204 | 403, or 404 where existence is private; another user's id; extra fields |

- A `401` must carry `WWW-Authenticate`. `403` means understood but refused; `404` may hide that a record exists. `429` may carry `Retry-After`. ([RFC 9110](https://datatracker.ietf.org/doc/html/rfc9110), [RFC 6585](https://datatracker.ietf.org/doc/html/rfc6585))
- One error format, with a stable code and a correlation ID. No stack traces, and no "email not found".

## Questions a story usually forgets
1. Who calls it: web, mobile, internal service, partner? Partners need their own client, scopes, limits, contract and way to be cut off.
2. Who can sign up: anyone, invited people, one company? How are first administrators made? Who gives and removes roles?
3. Is email verified before use? What happens to accounts that are never verified?
4. How long do sessions, links and codes last? What ends them?
5. What if a person loses their second factor? Who may reset it, and how do they prove who the person is?
6. What personal data is stored, for how long, and how is it exported and deleted? Is there a minimum age?
7. Expected sign-ups and sign-ins at peak, response time, and behaviour when the provider or email service is down.
8. Moving existing users: how do old password hashes and factors move?

## Passwords, MFA and passkeys
| Topic | Starting rule | Source |
|---|---|---|
| Length | At least 15 characters if the password is the only factor, at least 8 if always used with another. Allow at least 64 | NIST, OWASP Authentication |
| Rules | No forced mix of characters and no regular changes. Refuse common and breached passwords and say why. Force a change after a compromise | NIST |
| Reset token | Random, tied to one user, stored safely, single use, expires. Account unchanged until a valid token arrives | OWASP Forgot Password |
| After a reset | Tell the user by email, no automatic sign-in, end other sessions or offer to | OWASP Forgot Password |
| TOTP | 30-second step by default. Accept at most one earlier step, and each code once. Encrypt the seed. Limit attempts | RFC 6238, OWASP MFA |
| Passkeys | Server checks challenge, origin, RP ID and the user-verified flag. Preferred over codes because they resist phishing | OWASP MFA; [WebAuthn Level 3](https://www.w3.org/TR/webauthn-3/) is a Pointer for the exact steps |
| Recovery | Single-use recovery codes, stored hashed. Changing a factor needs a check with an existing factor, and a message to the user | OWASP MFA |
| Phishing resistance | Offer at least one phishing-resistant choice for NIST level AAL2. Passwords don't resist phishing | NIST |

## Emails
Verify address, welcome, reset link, password changed, new device or factor, factor removed, account locked, account deleted. For each: trigger, languages, sender, no secrets except the single-use link, what happens if sending fails, and no more than a set number per hour. The API answers without waiting for the email.

## Tests
| Kind | At least |
|---|---|
| unit | Password policy limits; expiry with a fake clock; role rules; provider errors mapped; logs hold no password, token, code or seed |
| integration | Whole signup, verify, sign-in, reset and MFA against the real provider and a mail catcher; two uses of one token at the same time; provider and email down; key rotation |
| e2e | Sign-up to first use; reset password; add and use TOTP; passkey with a virtual authenticator; keyboard only |
| security | OWASP Web A01, A04, A06, A07, A09 and API1 to API6 in `policies/owasp.md`; guessing; account discovery by text, status and time |
| performance | Sign-in at peak load, including password hashing cost |
| compliance | Consent record, export and deletion, including the copy held by the provider |

## Providers
| Product | Its job | Local test start | Source |
|---|---|---|---|
| Ory Kratos | Accounts, sign-in, recovery, verification and two-factor through an API. No screens: you build them | Compose quickstart, with a mail catcher. Pin a version | [Read](https://www.ory.com/docs/kratos/quickstart) |
| Keycloak | Accounts and sign-in server | `quay.io/keycloak/keycloak:<version>` with `start-dev`. Before production: a production database, your own TLS certificates and a new admin password | [Read](https://www.keycloak.org/getting-started/getting-started-docker) |
| OpenBao | Secrets and encryption management. It can also be an OpenID Connect provider (authorization code flow only) and create or check TOTP codes. It isn't a sign-up and password-reset product, so pair it with one | See its documentation | [Read](https://openbao.org/docs/what-is-openbao/), [OIDC](https://openbao.org/docs/secrets/identity/oidc-provider/), [TOTP](https://openbao.org/docs/secrets/totp/) |

## Sources
Read 29 December 2026: OWASP [Forgot Password](https://cheatsheetseries.owasp.org/cheatsheets/Forgot_Password_Cheat_Sheet.html), [Authentication](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html) and [Multifactor Authentication](https://cheatsheetseries.owasp.org/cheatsheets/Multifactor_Authentication_Cheat_Sheet.html) cheat sheets; [RFC 6238](https://datatracker.ietf.org/doc/html/rfc6238); [NIST SP 800-63B-4](https://pages.nist.gov/800-63-4/sp800-63b.html), in part: read the sections on synced passkeys and one-time codes before relying on them.
