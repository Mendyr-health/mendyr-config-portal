# Operations console · e003261

Read AGENTS.md and CLAUDE.md, including the installed Next.js documentation rule. Start at src/app/login and src/app/(portal)/layout.tsx. Dashboard and activity are operational views. Users, professionals and verification support account review. Bookings and query-info cover operations. Catalogue, configs and app-config control separate settings. Locate the actual resource key and save request before changing defaults.

Trace src/lib/AuthProvider.tsx, tokenStore.ts and jwt.ts into api.ts. NEXT_PUBLIC_API_BASE_URL is the origin and the client adds /api/v1. Use types.ts, labels.ts, format.ts, useResource.ts and useUrlParam.ts for existing data shapes, display and filter behavior. Match backend admin, configs and resource endpoints. Check mobile readers when changing a config value or its type. Never rely on hiding a button for authorization.

Use npm ci, npm run dev on an available port, npm run lint, npm run type-check and npm run build. Test restricted roles, expired login, empty lists, URL filter restoration, rejected saves and reload after a successful sandbox edit. Compare the persisted value with the consuming client.

## Trace a change from the screen

Start in `src/app/(portal)/<route>/page.tsx`. For new navigation use `src/components/shell/nav.ts` and check `PortalShell.tsx`. For a data change, locate the exported client object in `src/lib/api.ts` and look up its method and path in the [handler index](routes.md). All paths below omit the client’s version prefix.

| Screen | Follow this code | What to verify |
|---|---|---|
| app-config | registryApi.list → GET /configs/registry → src/components/config/ConfigKeyEditor.tsx → registryApi.save → PUT /configs/by-key/{key} | Compare the draft type with the registry definition. Save a test override, reload and reset it using current.id. Check the key query parameter when deep-linking. Verify the effective value after reset. |
| configs | configsApi and src/components/ConfigFormDialog.tsx | CRUD uses record IDs and PATCH /configs/{id}/toggle. Check both active and inactive rows. A registry key and a record ID are different identifiers. |
| query-info | src/components/QueryInfoFormDialog.tsx → queryInfoApi → /analytics | The result request uses the encoded name and /data?page=… while updates use the ID. Test pagination and an empty result with a safe read-only fixture. |
| bookings | src/components/bookings and adminApi → /admin/bookings | Check list and detail after cancel or reopen. Cancellation carries a reason. Confirm backend state and mobile visibility after reload. |
| verification | src/components/professionals → adminApi → /admin/professionals/{id}/review | Distinguish reviewing a single document from reviewing the entire profile. Refresh counts and the filtered queue. |
| catalogue | src/components/catalogue → /admin/catalog/services | Compare the saved service with the mobile /services response. Public web service slugs are maintained independently. |

## Diagnose a stale or inaccessible screen

1. Inspect `src/lib/AuthProvider.tsx` and `src/components/AuthGuard.tsx`. Portal roles include admin, super_admin and ops. The provider sets canWrite for admin and super_admin. Check server dependencies separately and test a forbidden write.
2. Check NEXT_PUBLIC_API_BASE_URL and inspect the resulting request for a duplicated /api/v1. A failed /auth/token/refresh can emit portal:session-expired. Verify the login redirect and that the old data disappears.
3. Follow useUrlParam → useDebounced → useResource. Check loader dependencies and the enabled flag. Previous results may stay visible during refresh. After a mutation inspect reload or setData, then hard-refresh to confirm persistence.
4. For a 404 on registry or reopen, compare the deployed backend revision with [the route table](routes.md) before changing the URL. A route present only on 1nov needs matching server support.
