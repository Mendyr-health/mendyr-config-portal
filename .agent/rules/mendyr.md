---
trigger: always_on
---
<!-- mendyr-guide:start -->
Use the Mendyr engineering rules for this console checkout. Follow local framework and security requirements first. Identify the owner and affected clients before editing. Check the deployed backend revision and run relevant checks. Use synthetic data and keep private details out of public PRs.

Name branches category/short-task and commits and PRs type(scope): imperative summary. Keep each repo in its own Git tree. Preserve unrelated edits. Report tests and unverified behavior.

Read the root AGENTS.md for the full map and feature guidance. The canonical sources are mendyr-config-portal/AGENTS.md and mendyr-config-portal/docs/repos/console.md. When accessible, prefer the current sources over an older snapshot. To refresh, run python3 scripts/sync_agent_guides.py from the portal checkout.

# Operations console · e003261

Read AGENTS.md and CLAUDE.md, including the installed Next.js documentation rule. Start at src/app/login and src/app/(portal)/layout.tsx. Dashboard and activity are operational views. Users, professionals and verification support account review. Bookings and query-info cover operations. Catalogue, configs and app-config control separate settings. Locate the actual resource key and save request before changing defaults.

Trace src/lib/AuthProvider.tsx, tokenStore.ts and jwt.ts into api.ts. NEXT_PUBLIC_API_BASE_URL is the origin and the client adds /api/v1. Use types.ts, labels.ts, format.ts, useResource.ts and useUrlParam.ts for existing data shapes, display and filter behavior. Match backend admin, configs and resource endpoints. Check mobile readers when changing a config value or its type. Never rely on hiding a button for authorization.

Use npm ci, npm run dev on an available port, npm run lint, npm run type-check and npm run build. Test restricted roles, expired login, empty lists, URL filter restoration, rejected saves and reload after a successful sandbox edit. Compare the persisted value with the consuming client.
<!-- mendyr-guide:end -->
