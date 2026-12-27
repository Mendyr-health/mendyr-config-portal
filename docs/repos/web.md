# Web · 675e0ca

## Architecture and tech stack

The Next.js App Router prebuilds the site. Interactive components run in the browser and call the configured API. Use package-lock.json for exact dependency versions and next.config.ts for export constraints.

| Concern | Locked stack | Responsibility |
|---|---|---|
| Runtime and build | Next.js 16.2.6, React 19.2.4, TypeScript 5.9.3 | Static export to out/. Images use unoptimized delivery. Check remotePatterns before adding image sources. |
| Styling | Tailwind CSS 4.3.3 via @tailwindcss/postcss, Radix UI, class-variance-authority, clsx and tailwind-merge | Reuse src/components/ui and src/lib/utils.ts. Check focus, keyboard interaction and responsive behavior when composing primitives. |
| Shared state | Redux Toolkit 2.12.0, React Redux 9.3.0 and RTK Query | src/store/index.ts, hooks.ts, api.ts and slices/{appSlice,authSlice,nurseSlice}.ts. Keep screen-only form state local. |
| Forms and data | React Hook Form 7.83.0, resolver adapters, Zod 3.25.76 and Yup 1.7.1 | Inspect the form’s existing resolver and validation files before choosing a schema library. Align transformed output with the submitted JSON. |
| Presentation | Framer Motion 12.43.0, Lucide, Sonner, TanStack Table 8.21.3 and Recharts 2.15.4 | Inspect existing feature components before adding animation, tables or graphs. Verify a dependency is imported on the relevant screen. |
| Language and analytics | i18next, react-i18next and @next/third-parties | src/app/layout.tsx wraps StoreProvider in I18nProvider, mounts the toaster and conditionally includes Google Analytics. Check src/i18n and src/lib/analytics.ts. |

### Choose the right data path

- A direct apiFetch caller supplies the full path and handles the Response. Check response.ok, the JSON envelope and the local error path. The login page also has a mock fallback.
- RTK Query in src/store/api.ts uses fetchBaseQuery with /api/v1/ already appended and cookie credentials included. Check the registered endpoints, middleware and cache keys before adding an endpoint. Avoid fetching the same record through both clients without an explicit refresh strategy.
- Static content is fixed during export. A new dynamic URL needs build-time parameters or a different rendering plan. For requests that need secrets, implement the operation in the authorized backend. NEXT_PUBLIC variables are visible in browser bundles.
- For deployment discrepancies compare the deployed SHA, the build-time API origin and the generated out/index.html. Test a direct nested URL as well as client navigation. Check credentialed CORS for the exact website origin.

## Feature entry points

Start at src/app/layout.tsx and src/app/globals.css for shared layout, fonts and scrolling. In src/app/(public), page.tsx is the marketing homepage, about owns founders, services owns service pages, contact handles enquiries and become-a-nurse is professional acquisition. Parentheses are route groups and do not appear in the URL. Check robots.ts and sitemap.ts for new public pages.

For login and patient registration trace src/app/(auth) into src/lib/api-client.ts. NEXT_PUBLIC_API_URL is the origin. Callers supply the path including its prefix. Login also references mock-session.ts. Check actual token use before treating a dashboard as connected. Follow src/app/(dashboard) into src/features/{patient,nurse,admin,super-admin}. Reuse src/components, src/lib/validators, schemas and date-of-birth.ts before duplicating form logic.

Waitlist and contact POST to /api/v1/waitlist and /api/v1/contacts. Matching literals were absent in the inspected backend API tree. Verify deployed OpenAPI and any gateway before claiming delivery. Exercise invalid, duplicate, offline and success states with test fixtures.

Use npm ci, npm run dev, npm run lint, npm run type-check, npx prettier --check "src/**/*.{ts,tsx,css,json}" and npm run build. See .github/workflows/pr-checks.yml and .github/pull_request_template.md. Vercel builds from repository root. Check / for Healthcare That Comes Home to You, /about for four profiles and mobile scrolling on both production hostnames. An older apps/patient build showed onboarding at / even when /about worked.

## Follow the actual browser request

`src/lib/api-client.ts` builds the URL from NEXT_PUBLIC_API_URL and includes credentials. The caller owns the path. Inspect requests in the browser before changing prefixes. The backend mounts auth under both /api and /api/v1.

| User action | First files to inspect | Evidence to collect |
|---|---|---|
| Change the home hero or waitlist | src/app/(public)/page.tsx and src/components/layout/public-layout.tsx | Verify / at narrow and desktop widths. Inspect the waitlist POST for email and source set to landing. Confirm storage with a synthetic submission. |
| Add a service page | src/lib/constants.ts → HEALTHCARE_SERVICES → src/app/(public)/services/[slug]/page.tsx | generateStaticParams derives paths from the list. Use a unique slug, test listing links, direct load, unknown slug, metadata and sitemap. Compare prices with core before changing copy. |
| Contact submission | src/app/(public)/contact/page.tsx → /api/v1/contacts | Check the serialized form against the deployed schema. Confirm retry preserves input and a failed request never displays success. |
| Wrong dashboard after login | src/app/(auth)/login/page.tsx → src/lib/onboarding.ts and mock-users.ts → src/hooks/use-auth.ts | Check /api/auth/login, /api/auth/me and /api/auth/logout in a clean browser session. Verify actual role, reload and sign-out. |
| Shared dashboard navigation | src/components/layout/DashboardShell.tsx and src/lib/nav-icons.ts | Open the target route directly for the intended role and a disallowed role. Confirm permissions at the API too. |

**Login diagnostic:** the catch block calls inferRoleFromEmail and saveMockSession. Reproduce with an unreachable API and compare with a rejected credential response. A rendered dashboard can come from mock state. Never treat the inferred role as proof of backend authorization.

For super-admin changes inspect `src/features/super-admin/useAdmins.ts` and `useAuditLogs.ts`. For nurse search inspect `src/features/admin/useNurses.ts`. Check the [route index](routes.md) and any gateway before assuming these client paths are implemented. Search both backend refs for waitlist and contacts when debugging lead capture.

For a lead that appears missing, inspect `src/features/admin/useWaitlist.ts` and `useContacts.ts`. Both read /api/v1/search with query parameters. Compare the filters and returned fields with the original submission before changing either form. A successful write alone cannot establish that the admin list can retrieve it.

## Naming examples

Use lowercase route segments such as `become-a-nurse` and preserve `[slug]` for dynamic service paths. Use `ServiceCard.tsx` for a feature component beside PascalCase peers and `useServices.ts` for its feature hook. Shared hooks follow adjacent files such as `src/hooks/use-auth.ts`. Follow `authSlice.ts` for Redux modules, `selectCurrentUser` for a selector and `handleWaitlistSubmit` for an event handler. Changing a label must preserve the service slug unless the task includes URL migration.

| Artifact | Example |
|---|---|
| Branch | `feature/add-service-filters` |
| Commit | `feat(services): filter cards by category` |
| PR title | `feat(services): let visitors filter home care services by category` |

## Public website settings

The public layout mounts `WebsiteProvider` in `src/lib/website.tsx`. It reads `configs["app.website"]` from `GET /api/v1/configs/app?platform=web` once per mount. The backend owns the defaults and saved values. Home, About Us, Contact, header and footer share the result. Use bundled copy when the request fails or validation fails. Check a direct page load, a custom tab, an edited contact address, and reset after refresh.
