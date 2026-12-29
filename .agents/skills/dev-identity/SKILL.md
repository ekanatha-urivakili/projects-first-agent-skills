---
name: dev-identity
description: Optional. Build and test signup, sign-in, password reset, MFA, TOTP and passkeys, with unit tests for our rules and integration tests against a real local Ory, Keycloak or OpenBao. Use when a change touches accounts or sign-in.
---
# Identity: implementation and tests
Use after both gates pass, with `dev-testing`. Rules and test cases: `policies/identity-api.md`.

1. **Say who does what** in `design/02-architecture.md`: which system stores accounts, checks passwords, sends email, issues tokens and holds secrets. Never let two systems own the same password. A new provider is a new supplier: `req-integrations` and a person's approval.
2. **Don't write your own** password hashing, token signing, TOTP or WebAuthn checks. Use the provider or a maintained library. Auth changes need a person's review (`agent-guardrails`).
3. **Unit tests** cover our code: input limits, role rules, provider errors mapped to our status codes, same answer for known and unknown accounts, no secrets in logs. Use a fake clock for expiry.
4. **Integration tests** run against the real provider, locally or in a throwaway container. A mock can't prove a token, redirect or session works.
   - Pin the provider to the version production uses, and load its test configuration from a file in the repository.
   - Create fresh synthetic users for each run and delete them after. Read email from a local mail catcher. Never send real email.
   - Generate TOTP codes from the test user's seed. For passkeys, use the browser's virtual authenticator (`dev-e2e-playwright`).
   - Force failures: provider down, slow, wrong issuer, wrong audience, expired token, rotated signing key, revoked session.
   - Also prove our API still refuses a valid user who lacks the role or doesn't own the record.
5. **By provider** (starting points in `policies/identity-api.md`): Ory Kratos and Keycloak manage accounts and sign-in. OpenBao mainly stores and issues secrets: test that the service gets only its own secrets, renews before the lease ends, and fails closed when OpenBao is sealed or down.
6. Never use a provider's development mode, default admin password or test keys in staging or production. Check this in the deployment pipeline.
7. Run them in CI on every change to accounts, sign-in or provider configuration. Put the TC id in each test name and report the ones that could not run.
