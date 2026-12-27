# Mendyr engineering map

This repo hosts the shared map. Paths in each guide are relative to the checkout named in the table. Open the parent Mendyr folder for cross-repo work and reference mendyr-config-portal/AGENTS.md explicitly. Read the target repo’s own instructions first. The Next.js rules below apply to console code only.

## Where to start

| Guide | Local checkout | Responsibility and architecture |
|---|---|---|
| [Web](docs/repos/web.md) | mendyr-frontend | Next.js App Router, React, TypeScript, Tailwind. Public website, forms, role dashboards. |
| [Core](docs/repos/core.md) | Mendyr-Backend | GitHub mendyr-backend. FastAPI, Pydantic, SQLAlchemy, Alembic, Celery. Business rules and persisted state. |
| [Mobile](docs/repos/mobile.md) | mendyr-mobilev1 | Expo Router, React Native, TypeScript. Patient and professional device flows. |
| [Console](docs/repos/console.md) | mendyr-config-portal | Next.js, TypeScript, Tailwind. Operator tools and configuration. |
| [Assessment](docs/repos/assessment.md) | Restricted access | Document assessment and review handoff. |

## Architecture at a glance

| Guide | Execution model | State and integration boundary |
|---|---|---|
| [Website](docs/repos/web.md#architecture-and-tech-stack) | Next.js static export served by Vercel | Redux and browser fetch. Inspect direct calls and RTK Query separately. |
| [Console](docs/repos/console.md#architecture-and-tech-stack) | Next.js App Router and protected browser views | Per-tab bearer session, URL filters and resource hooks |
| [Mobile](docs/repos/mobile.md#architecture-and-tech-stack) | Expo Router on native devices and web | React Query cache and platform-specific token storage |
| [Core](docs/repos/core.md#architecture-and-tech-stack) | FastAPI processes plus Celery worker and scheduler | PostgreSQL/PostGIS, Redis and external providers |
| [Assessment](docs/repos/assessment.md#architecture-and-tech-stack) | Restricted Python API | Confirm the authorized contract before assuming a connection to core |

For a shared change, identify which process owns the value, when it is computed and which clients cache it. For example, a catalogue update can reach the mobile API immediately while a static web service page still needs a new export. Dependency versions in the guides describe inspected files. Check the current lockfile or manifest before selecting an API.

## Before editing across repositories

Use the [API handler index](docs/repos/routes.md) to match a request to its Python handler on each backend branch. Check the deployed revision before choosing a base. A branch comparison cannot identify the running version.

| Client | Origin variable | Path handling |
|---|---|---|
| Website | NEXT_PUBLIC_API_URL | apiFetch receives the whole path, including /api/auth or /api/v1 |
| Console | NEXT_PUBLIC_API_BASE_URL | request adds /api/v1 |
| Mobile | EXPO_PUBLIC_API_URL | api adds /api/v1. Use a reachable host on physical devices. |

### Example: a professional cannot accept a booking

1. In mobile src/app/pro.tsx capture the request ID, HTTP method and status with synthetic data. Compare the open queue and assigned list.
2. In core check POST /bookings/{booking_id}/accept on the deployed branch. Inspect permissions and concurrent assignment before editing UI state.
3. Compare patient.tsx detail and console bookings after refresh. If the server already returns the right state, narrow the edit to the stale client.
4. In the PR list each repo inspected, the observed failure, the smallest change, verification results and any deployment dependency.

### Find the owner quickly

From the parent directory, run these read-only searches. Use git grep for tracked code so local build artifacts and environment files stay out of results.

```sh
git -C mendyr-config-portal grep -n registryApi -- src
git -C Mendyr-Backend grep -n '/registry' origin/1nov -- app/api
git -C mendyr-mobilev1 grep -n 'professional/requests' -- src
git -C mendyr-frontend grep -n 'apiFetch(' -- src/app
```

To refresh the index, fetch origin in Mendyr-Backend, then run `python3 scripts/api_map.py` in mendyr-config-portal with both checkouts side by side. Review added and removed routes against router registration before committing. Keep new private endpoints out of public documentation.

## Change routing

Start with the surface the user names. Follow its actual request to the registered route, schema, service and storage. Search each consumer for the path and field before deciding scope. Record reviewed repos even when no edits are needed.

| Request | Start | Check alongside it |
|---|---|---|
| SEO, founders, public navigation | Web public routes | Static content stays local. For forms verify handler, validation, submission and errors. |
| Login, refresh, roles | Core auth and dependencies | Web, mobile, console session storage, expiry, role gates and logout |
| Booking cancellation or status | Core bookings, visits and notification service | Patient and professional views, console bookings, payment/refund consequences and push destinations |
| Prices, offers, service availability | Core catalog, pricing and configs | Console catalogue and configs, mobile checkout, web service copy. Compare displayed and charged units. |
| Professional approval | Core professionals and console verification | Mobile professional state, notifications, web nurse onboarding. Trace actual assessment calls before assuming integration. |
| OCR, score weights, report format | Assessment | Check consumers of the result and manual review thresholds. Keep approval policy separate from extraction. |
| Push delivery | Core push integration and worker | Mobile registration, permissions, foreground handling and tap route |
| Revenue, wallet or refunds | Core payments, wallet, payouts and webhooks | Console metrics, mobile receipts, web consumers. Test retries and duplicate events. |

## Working agreement

Local rules and existing contracts take precedence. The following are proposed defaults where a repo has no rule. Branch history varies.

1. Run git status -sb, git remote show origin and git log -5 --oneline per checkout. Verify the PR base and deployed branch separately. Backend main and 1nov diverge. Never combine them automatically. Preserve unrelated work, including untracked files.
2. Choose a branch and scope using the [naming conventions](#naming-conventions). Share the task slug across companion branches.
3. Open one PR per changed repo. Link the issue and companion PRs, describe behavior, affected roles, contract examples with fake data, tests, screenshots for UI, migration order and rollback. Follow each PR template.
4. Add compatible API fields first. Test old clients, missing values and permission failures. Release server support before consumers, especially installed mobile versions. Retire old fields only after adoption. For rollback restore compatible clients before dropping server support.
5. Run the guide’s checks in each changed checkout. Report what ran, failures and untested paths. Use synthetic records. Never copy secrets, real patient documents or private service internals into public PRs. Do not run production workflows as tests.

## Naming conventions

These defaults apply when a repository has no more specific rule. Examples in the guides illustrate proposed changes. Check existing identifiers before adding new ones.

### Branches

Use `<category>/<short-kebab-case-task>`. Name the action and its object. For example, use `fix/refresh-booking-status` in both clients when fixing the same stale status. Use the category appropriate to each repo even if a companion change has a different type.

| Branch category | Commit or PR type | Example branch |
|---|---|---|
| feature | feat | `feature/add-booking-filters` |
| fix or existing bugfix | fix | `fix/handle-expired-session` |
| architecture | refactor for a behavior-preserving change | `architecture/extract-api-client` |
| tech-debt or chore | test, chore, build or ci | `chore/test-booking-retries` |
| docs | docs | `docs/map-config-readers` |

### Commit messages and PR titles

Use **`type(scope): imperative summary`** for both. Use a lowercase type, a short lowercase feature scope such as `auth`, `app-config` or `bookings`, and a verb describing the change. Omit the trailing period. Use `perf` for performance improvements and `style` for formatting-only work. Put issue links and lengthy context in the body unless local rules require a title prefix.

- One commit describes one reviewable change. For example, `test(bookings): cover duplicate acceptance`.
- The PR title describes the overall result. For example, `fix(bookings): prevent two professionals from accepting the same booking`. Use the same title for a squash commit if appropriate.
- For an incompatible contract change, use `feat(bookings)!: require a cancellation reason` and add a `BREAKING CHANGE:` footer explaining migration and deployment order. Check older mobile versions before removing compatibility.
- Replace vague titles such as `fix: changes` with a specific action such as `fix(auth): clear cached bookings on logout`. Mark drafts in GitHub. Keep branch names and titles free of personal data.

### Code and contract names

Use PascalCase for components, types and Python classes. Use camelCase for TypeScript functions and variables, use-prefixed hooks, snake_case for Python functions and modules, and UPPER_SNAKE_CASE for environment keys. Match existing filenames in the target directory. Name booleans by the question they answer, such as `isActive`, `hasAccess` or `canWrite`. Include units in ambiguous names, such as `timeoutMs` or `amount_paise`.

Keep route segments, JSON keys, config keys, database columns and query keys stable. Translate wire names at a deliberate boundary, for example `booking_id` to `bookingId` in a client adapter. Search readers and writers before renaming a shared identifier.

See examples for [web](docs/repos/web.md#naming-examples), [console](docs/repos/console.md#naming-examples), [mobile](docs/repos/mobile.md#naming-examples), [core](docs/repos/core.md#naming-examples) and [assessment](docs/repos/assessment.md#naming-examples).

## Keeping this useful

When adding a feature, update its guide with entry point, data owner, callers, test and failure cases. Recheck paths after moves. Compare git rev-parse --short HEAD to each guide’s baseline. Use git diff <baseline> HEAD --stat inside that repo. Check remote branches before assuming a feature is absent.

When a feature changes ownership, update this map and link the guide PR from the implementation PR. Keep private implementation notes in the restricted checkout.

## Console framework instructions

<!-- BEGIN:nextjs-agent-rules -->

# This is NOT the Next.js you know

This version has breaking changes — APIs, conventions, and file structure may all differ from your training data. Read the relevant guide in `node_modules/next/dist/docs/` (resolved from this file's directory; in monorepos the `next` package may not be visible from the repo root) before writing any code. Heed deprecation notices.

This block is written and re-added by `next dev` — verify at `node_modules/next/dist/server/lib/generate-agent-files.js`. Removing it from a diff only re-creates the uncommitted change; committing it with your work keeps the tree clean.

<!-- END:nextjs-agent-rules -->
