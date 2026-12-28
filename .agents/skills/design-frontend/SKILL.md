---
name: design-frontend
description: Plan UI design libraries, component architecture, styling, accessibility and browser security for React, Next.js, Angular, Vue, TypeScript, Vite, Tailwind, CSS, HTML and JavaScript. Use alongside design-architecture for any web UI.
---
# Frontend and UI design rules

Needs confirmed requirements: if `python3 scripts/check_requirements.py --gate` fails, stop and use `req-start`. Normally `design-architecture` brings you here; if there is no `design/` yet, begin with `design-start`.

Read `policies/frontend-ui.md`. Record UI components, library choices, accessibility targets and security boundaries in `design/02-architecture.md` and `design/05-test-plan.md`. If the project has no browser UI (for example a CLI, library or API-only service), skip this skill and note why in a sentence in `design/02-architecture.md` (not an `N/A frontend:` line, which `check_design.py` rejects).

1. **Follow the repository first**: if the codebase already uses a frontend framework and UI component library, extend it rather than adding a second component library (`dev-code-reuse`). Proposing a new UI library needs a person's approval (`agent-guardrails`) and an entry in the Decisions table of `design/02-architecture.md`.
2. **Choose UI libraries by evidence**: evaluate options in `policies/frontend-ui.md` (React/Next.js, Angular, Vue/Nuxt, TypeScript, Vite, Tailwind, CSS, HTML, JavaScript) against WCAG 2.2 AA accessibility, SSR/RSC compatibility, bundle size, theming/design-token fit, licence and active maintenance. Verify the current version, and the licence of that exact version, on the official page with link and date (`agent-grounding`). A commercial licence or licence key is a person's decision.
3. **Rendering and state boundaries**:
   - Separate server state (fetched/cached API data) from local UI state.
   - For Next.js or SSR frameworks, keep server-only logic and secrets strictly on the server and push interactive client boundaries to leaf components.
   - Enforce TypeScript `"strict": true` (or explicit runtime boundary validation in JavaScript) and share typed API contracts with the backend.
4. **Styling, design tokens and semantic HTML**:
   - Define colours, typography, spacing and radii as semantic design tokens (Tailwind `@theme` or CSS custom properties) instead of scattered raw values.
   - Use semantic HTML landmarks, heading hierarchy and native controls before ARIA; honour `prefers-reduced-motion` and verify WCAG contrast in light and dark modes.
5. **Browser security**:
   - Never put secrets in client bundles or public env vars (`NEXT_PUBLIC_*`, `VITE_*`, `NUXT_PUBLIC_*`, `REACT_APP_*`).
   - Escape untrusted and AI-generated content by default; sanitise any rendered HTML and define a Content Security Policy (CSP).
   - Treat client-side route guards and hidden controls as UX only; every sensitive read and mutation must be enforced by the backend.
6. **Performance and E2E verification**: tie JS bundle ceilings and Core Web Vitals (`LCP`, `INP`, `CLS`) to `NF` requirements and map critical `US` journeys, refusal states, keyboard navigation and accessibility scans to `e2e` test cases (`dev-e2e-playwright`).
