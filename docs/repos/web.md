# Web · 675e0ca

Start at src/app/layout.tsx and src/app/globals.css for shared layout, fonts and scrolling. In src/app/(public), page.tsx is the marketing homepage, about owns founders, services owns service pages, contact handles enquiries and become-a-nurse is professional acquisition. Parentheses are route groups and do not appear in the URL. Check robots.ts and sitemap.ts for new public pages.

For login and patient registration trace src/app/(auth) into src/lib/api-client.ts. NEXT_PUBLIC_API_URL is the origin. Callers supply /api/v1. Login also references mock-session.ts. Check actual token use before treating a dashboard as connected. Follow src/app/(dashboard) into src/features/{patient,nurse,admin,super-admin}. Reuse src/components, src/lib/validators, schemas and date-of-birth.ts before duplicating form logic.

Waitlist and contact POST to /api/v1/waitlist and /api/v1/contacts. Matching literals were absent in the inspected backend API tree. Verify deployed OpenAPI and any gateway before claiming delivery. Exercise invalid, duplicate, offline and success states with test fixtures.

Use npm ci, npm run dev, npm run lint, npm run type-check, npx prettier --check "src/**/*.{ts,tsx,css,json}" and npm run build. See .github/workflows/pr-checks.yml and .github/pull_request_template.md. Vercel builds from repository root. Check / for Healthcare That Comes Home to You, /about for four profiles and mobile scrolling on both production hostnames. An older apps/patient build showed onboarding at / even when /about worked.
