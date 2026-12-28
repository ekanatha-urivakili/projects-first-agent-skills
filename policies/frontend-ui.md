# Frontend & UI design libraries reference

Checked 28 December 2026. Starting point for `design-frontend`, `design-architecture`, `dev-e2e-playwright`, and `req-pr-review`.

External library links below are **Pointers** to official project documentation—verify current versions, licences, peer dependencies, and security advisories on the official page before adopting any library (`agent-grounding`, `agent-guardrails`).

## 1. UI design library selection criteria
Before choosing a UI component library (or adding a new one), evaluate against confirmed requirements (`NF`, `CR`, `US`):
1. **Accessibility (WCAG 2.2 AA)**: Built-in keyboard navigation, focus trapping, ARIA roles/attributes, and screen-reader announcements (Pointer: [w3.org/WAI/standards-guidelines/wcag](https://www.w3.org/WAI/standards-guidelines/wcag/)).
2. **Rendering & bundle fit**: Supports your framework's rendering model (SSR, streaming, React Server Components, hydration) and tree-shaking without blowing client performance budgets (`NF`).
3. **Styling & theming fit**: Cleanly supports design tokens (CSS custom properties / Tailwind CSS) without fighting specificity overrides.
4. **Maintenance & licence**: Active maintenance, compatible open-source licence (e.g., MIT/Apache-2.0), and minimal transitive dependency bloat.
5. **One library per app**: Follow `dev-code-reuse`—never mix two competing component libraries in the same app without an explicit architectural decision (`design/02-architecture.md`).

## 2. Ecosystem & UI library reference matrix

| Ecosystem | Recommended UI library options (Pointers) | Core stack & architecture rules |
| --- | --- | --- |
| **React** | **Headless + Tailwind**: [Radix UI](https://www.radix-ui.com/), [React Aria](https://react-spectrum.adobe.com/react-aria/), [shadcn/ui](https://ui.shadcn.com/) (owned source code)<br/>**Full Design System**: [MUI](https://mui.com/), [Mantine](https://mantine.dev/), [Chakra UI](https://chakra-ui.com/) | Keep components small and composable; separate server state (query/cache library) from local UI state; avoid `useEffect` for derived state or data transforms; key list items with stable IDs (never array index on mutable lists). |
| **Next.js** | Same React libraries above — verify **React Server Components (RSC)** compatibility (interactive primitives belong inside `'use client'` leaf components) | Default to Server Components; push `'use client'` boundaries to the smallest interactive leaves; never pass secrets or server-only modules into Client Components; validate all Server Actions / Route Handlers on the server (auth + schema + CSRF/origin). |
| **Angular** | [Angular Material](https://material.angular.dev/), [Angular CDK](https://material.angular.dev/cdk/categories), [PrimeNG](https://primeng.org/) | Prefer standalone components, Signals for fine-grained reactive state, `OnPush` change detection, and `strictTemplates: true`; use typed reactive forms and route guards backed by real server-side auth checks. |
| **Vue / Nuxt** | **Headless + Tailwind**: [Reka UI](https://reka-ui.com/) (Radix Vue)<br/>**Full Design System**: [PrimeVue](https://primevue.org/), [Vuetify](https://vuetifyjs.com/) | Prefer Composition API (`<script setup lang="ts">`) with typed `defineProps` / `defineEmits`; keep Pinia/stores focused on shared app state; never trust client-side route guards as a substitute for server auth. |
| **TypeScript** | Official docs — Pointer: [typescriptlang.org](https://www.typescriptlang.org/docs/) | Enable `"strict": true` (including `noUncheckedIndexedAccess` where feasible); share or generate API request/response types from the backend contract; validate runtime inputs at API boundaries (TypeScript types vanish at runtime); avoid `any` and unsafe `as` casts. |
| **JavaScript** | MDN Web Docs — Pointer: [developer.mozilla.org](https://developer.mozilla.org/en-US/docs/Web/JavaScript) | Use ES modules, `const` by default, strict equality (`===`), and `AbortController` to cancel stale fetches; avoid mutating shared state and never use `eval`, `new Function`, or unsanitised `innerHTML`. |
| **Vite** | Official docs — Pointer: [vite.dev](https://vite.dev/guide/) | Use route-level lazy loading / code splitting for heavy screens; inspect bundle sizes against `NF` budgets; remember all `VITE_*` env vars are bundled publicly into client JS and must never hold secrets. |
| **Tailwind CSS** | Official docs — Pointer: [tailwindcss.com](https://tailwindcss.com/docs) | Define brand colours, typography, spacing, and radii as semantic design tokens (`@theme` / CSS variables) rather than scattering raw hex values; extract repeated multi-element patterns into framework components rather than long `@apply` chains; verify light/dark contrast ratios. |
| **CSS** | MDN CSS — Pointer: [developer.mozilla.org](https://developer.mozilla.org/en-US/docs/Web/CSS) | Use CSS custom properties for theming, logical properties (`margin-inline`, `padding-block`) for RTL readiness, modern layout (`grid`, `flex`, container queries), and `@media (prefers-reduced-motion: reduce)` for animations; avoid `!important` wars. |
| **HTML** | MDN HTML — Pointer: [developer.mozilla.org](https://developer.mozilla.org/en-US/docs/Web/HTML) | Use semantic landmarks (`<header>`, `<nav>`, `<main>`, `<footer>`), one logical heading hierarchy (`<h1>`–`<h6>`), native `<button>`, `<a>`, `<label for>`, and `<form>` controls before reaching for ARIA; always provide meaningful `alt` text (or `alt=""` for decorative images). |

## 3. Frontend security, performance & testing non-negotiables
- **Zero client secrets**: Any variable prefixed `NEXT_PUBLIC_*`, `VITE_*`, `NUXT_PUBLIC_*`, or `REACT_APP_*` is public to every user's browser (`design-deployment`). Never embed API keys, signing secrets, or admin tokens in frontend code.
- **XSS & untrusted/AI content**: Escape by default; never pass untrusted or LLM-generated HTML/Markdown to `dangerouslySetInnerHTML`, `v-html`, or `[innerHTML]` without a strict, vetted sanitiser and Content Security Policy (CSP).
- **Client-side auth is UX only**: Hiding a button or redirecting in a router improves UX, never security—every sensitive read and mutation must be authorised on the backend (`policies/backend-architecture.md`).
- **Core Web Vitals & budgets**: Define measurable targets in `requirements/05-nfr.md` (e.g., LCP, INP, CLS, JS bundle ceiling) and test them in `design/05-test-plan.md`.
- **Browser E2E & accessibility verification**: Cover every critical `US` journey, error/refusal state, keyboard navigation path, and automated accessibility scan in Chromium using `dev-e2e-playwright` (local screenshots/GIFs stay in gitignored `e2e-evidence/`).
