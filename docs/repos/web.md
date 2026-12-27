# Web · 675e0ca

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
