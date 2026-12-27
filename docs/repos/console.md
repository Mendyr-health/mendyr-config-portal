# Operations console · e003261

Read AGENTS.md and CLAUDE.md, including the installed Next.js documentation rule. Start at src/app/login and src/app/(portal)/layout.tsx. Dashboard and activity are operational views. Users, professionals and verification support account review. Bookings and query-info cover operations. Catalogue, configs and app-config control separate settings. Locate the actual resource key and save request before changing defaults.

Trace src/lib/AuthProvider.tsx, tokenStore.ts and jwt.ts into api.ts. NEXT_PUBLIC_API_BASE_URL is the origin and the client adds /api/v1. Use types.ts, labels.ts, format.ts, useResource.ts and useUrlParam.ts for existing data shapes, display and filter behavior. Match backend admin, configs and resource endpoints. Check mobile readers when changing a config value or its type. Never rely on hiding a button for authorization.

Use npm ci, npm run dev on an available port, npm run lint, npm run type-check and npm run build. Test restricted roles, expired login, empty lists, URL filter restoration, rejected saves and reload after a successful sandbox edit. Compare the persisted value with the consuming client.
