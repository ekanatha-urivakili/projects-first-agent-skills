---
name: dev-e2e-playwright
description: Write and run Playwright end-to-end tests in Chromium for user stories, with local screenshots and GIFs, refusals, accessibility scans and sign-in state. Use for browser e2e tests after the requirements gate passes.
---
# Playwright end-to-end tests

Playwright facts below were read on playwright.dev on 28 December 2026. Check the installed version and its documentation before relying on an option. If the repository already uses another browser test tool, keep it and ask before adding Playwright: it is a new dependency (`agent-guardrails`).

1. **Choose journeys** from the `e2e` lines in `design/05-test-plan.md`. Test rules and edge cases lower down, as unit or integration tests.
2. **Tag each test with its TC and US id**, so results trace to requirements:
   ```ts
   import { test, expect } from './evidence';

   test('person approves an invoice', { tag: ['@e2e', '@TC-3', '@US-1'] }, async ({ page }) => {
     await page.goto('/invoices/example');
     await page.getByRole('button', { name: 'Approve' }).click();
     await expect(page.getByRole('status')).toHaveText('Approved');
   });
   ```
   Run one case with `npx playwright test --grep "@TC-3\b"`. Without `\b` it also runs TC-30.
3. **Locate as a person would**: `getByRole`, `getByLabel`, `getByText`. Avoid CSS and XPath ([best practices](https://playwright.dev/docs/best-practices)).
4. **Use assertions that wait**: `await expect(locator).toBeVisible()`, not `expect(await locator.isVisible()).toBe(true)`. Never use a fixed sleep.
5. **Keep tests separate**: each creates its own synthetic data and passes alone, in any order and in parallel.
6. **Stub outside services** with `page.route`. Test only what you control.
7. **Cover** the main path, one refusal (no permission, wrong input or a limit reached), a failed request, double submit, and keyboard-only use.
8. **Accessibility**: scan each main page with [`@axe-core/playwright`](https://playwright.dev/docs/accessibility-testing) using the WCAG tags in the NF lines. A scan does not find every problem, so keep a manual check in the test plan.
9. **Sign-in state** goes in `playwright/.auth`, which must be in `.gitignore`: it can be used to act as that account ([authentication](https://playwright.dev/docs/auth)). Use test accounts from environment variables.
10. **Never point tests at production** by default. Traces, reports and logs can hold sensitive data, so upload them only to a trusted store.
11. **A flaky test is a bug**: find the cause. Don't hide it with more retries, `test.skip` or a longer timeout.

## Set up
Copy these into the project and match the command, port and folders to it. Run them from the project folder.

| File here | Copy to | What it does |
|---|---|---|
| [playwright.config.ts](playwright.config.ts) | `playwright.config.ts` | Runs in Chromium, records video locally ([options](https://playwright.dev/docs/test-configuration)) |
| [evidence.ts](evidence.ts) | `tests/e2e/evidence.ts` | Import `test` and `expect` from here. Each test saves a screenshot of how it ended; `snap('step name')` saves one on the way |
| [example.spec.ts](example.spec.ts) | `tests/e2e/example.spec.ts` | A small page inside the test, to prove the set-up. Replace it with real journeys |

The configuration starts your app with `npm run start`. To try the example before there is an app, set an address so that nothing is started:
```sh
E2E_BASE_URL=http://localhost:3000 npx playwright test --project=chromium example
```

`scripts/make_gifs.py` is part of this kit and needs `ffmpeg`. Add these to `.gitignore` before the first run:
```text
playwright/.auth/
playwright-report/
test-results/
e2e-evidence/
```

## Run in Chromium
```sh
npx playwright install --with-deps chromium
npx playwright test --project=chromium
python3 scripts/make_gifs.py
```
Chromium is the baseline. Add Firefox, WebKit or a phone as another project when an NF line names it.
In CI, run `npm ci` and the first two commands. Report the real pass, fail and flaky counts (`dev-testing`).

## Screenshots and GIFs
- They stay on this computer, in `e2e-evidence/screenshots/` and `e2e-evidence/gifs/`. Never commit them or force-add them.
- Playwright empties `test-results/` at the start of each run, so make the GIFs before the next run.
- Each run replaces the screenshots of the tests it runs. A renamed or deleted test leaves its old pictures and GIFs behind, so check the file times before you rely on one.
- Open them and look, for a broken layout, wrong text, a missing state or private data. Then show them to the person.
- `data-private` hides an element in screenshots only. Videos, GIFs and traces show everything, so use synthetic data.
- A picture supports a test. It doesn't replace an assertion.
