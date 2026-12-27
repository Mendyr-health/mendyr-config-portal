# Mobile · 4e30371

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
