# Mobile · 4e30371

## Architecture and tech stack

This is an Expo Router application with separate native and web targets. The following versions come from package-lock.json. A developer’s package.json may contain local edits, so compare it with the lockfile before upgrading.

| Layer | Stack | Code boundary |
|---|---|---|
| Runtime | Expo SDK 55 (55.0.32), React Native 0.83.10, React 19.2.0, TypeScript 5.9.3 | app.json and package.json control app identity, entry and dependencies. Check native compatibility before changing an Expo module. |
| Routing | Expo Router 55.0.18, React Navigation 7, safe-area context and native screens | src/app/_layout.tsx defines the stack. Resolve route names against files and check app-tabs.web.tsx for web behavior. |
| Remote state | TanStack React Query 5.105.0 | QueryClientProvider wraps AuthProvider inside SafeAreaProvider. Follow query keys and invalidation in the screens. Keep draft selections separate from server responses. |
| Device state | Expo SecureStore 55.0.18 and AsyncStorage 2.2.0 | src/lib/api.ts selects SecureStore on native and AsyncStorage on web. Check token removal on both platforms. Browser storage has different exposure and persistence. |
| UI and packaging | React Native Web, shared UI primitives, Expo app configuration and EAS profiles | Inspect src/components, src/constants, app.json and eas.json together when changing platform-specific behavior. |

### Startup, request and release boundaries

1. Follow the root providers through src/providers/auth.tsx and src/app/index.tsx. Trace restoreToken before changing the initial redirect. Test a cold launch with no token, a valid token and a rejected refresh.
2. A screen registers a query, the API helper builds a bearer request and React Query stores the response under its key. If a write succeeds while an old value persists, compare the mutation’s invalidations with the exact detail and list keys before changing polling intervals.
3. EXPO_PUBLIC_API_URL is public client configuration. Verify the device can reach the same backend as the simulator. A loopback address on a phone targets the phone itself.
4. For changes involving permissions or native dependencies, test a rebuilt native binary. For rendering changes compare web and device safe areas, keyboard handling and navigation after resume. Check the Android workflow before assuming a local web preview represents the packaged app.

## Feature entry points

Read AGENTS.md for Expo SDK guidance. Start at src/app/_layout.tsx for providers and index.tsx for routing. Check onboarding.tsx, login.tsx and register.tsx for entry flows. Patient and professional experiences start in patient.tsx and pro.tsx. Search for the visible label within the screen before adding a new route. Reuse src/components/ui.tsx, icons.tsx and platform variants such as app-tabs.web.tsx.

src/providers/auth.tsx coordinates sessions. src/lib/api.ts adds /api/v1 to EXPO_PUBLIC_API_URL, handles bearer tokens and excludes login, register, refresh and logout from automatic refresh. Use a device-reachable origin. Align src/lib/types.ts with backend responses. Inspect location.ts for location behavior and pro-notification-banner.tsx for in-app alerts. Check app.json, eas.json and .github/workflows/android-apk.yml for native packaging changes.

Use npm ci on a clean checkout, npm run start, npm run lint and npm run typecheck. Test cold start, expired token, offline recovery, denied permissions and both roles. For notifications test foreground, background and terminated app taps against the matching backend branch. Expo web alone cannot verify native delivery.

## Follow the React Query data flow

The paths below are arguments to `src/lib/api.ts`. It adds /api/v1. Inspect the [handler index](routes.md) for the corresponding server revision.

| Screen and query key | Read | After a write |
|---|---|---|
| src/app/patient.tsx · services, addresses | /services and /addresses | Create and edit an address, invalidate addresses and verify the selected address before submitting. |
| patient.tsx · bookings, booking-detail plus selectedBookingId | /bookings?page_size=100 and /bookings/{id} | POST /bookings or /bookings/{id}/cancel. Compare list and selected detail after refetch. Test a user with more than one page. |
| src/app/pro.tsx · pro | /professionals/me | Verify profile edits survive app restart. Check that the session belongs to the correct professional. |
| pro.tsx · requests, pro-bookings | /bookings/professional/requests and /bookings/professional/mine?page_size=100 | POST /bookings/{id}/accept. Confirm the request leaves the queue and the accepted item appears once in assigned work. |

### Debug a missing professional alert

The requests and pro-bookings queries poll every five seconds in the inspected screen. Check whether the request appears in the API response before debugging `src/components/pro-notification-banner.tsx`. The web permission check uses the browser Notification API. Test it separately from Android background delivery. On backend main the requests and accept endpoints were absent. Confirm the server branch before investigating notification permissions.

### Reproduce a race

Use two authorized professional test accounts and one synthetic patient booking. Accept from both devices, check the winning assignment on the server, refresh both queues and reopen the patient detail. Record how the losing client recovers. For stale account data, test sign-out followed by a different login on the same device and inspect query cache ownership in src/providers/auth.tsx and src/app/_layout.tsx.

## Naming examples

Keep Expo route files lowercase, for example `src/app/patient.tsx`. Follow `app-tabs.tsx` and `app-tabs.web.tsx` for platform variants with the same exported component name. Prefer `booking-summary.tsx` exporting `BookingSummary` for a reusable view. Use `useBookingDetail` for a hook and `selectedBookingId` for screen state. Preserve the existing query key `['booking-detail', selectedBookingId]` when invalidating that detail. Keep the list key `['bookings']` separate.

| Artifact | Example |
|---|---|
| Branch | `fix/refresh-booking-status` |
| Commit | `fix(patient): invalidate booking detail after cancellation` |
| PR title | `fix(bookings): refresh the patient list and detail after cancellation` |
