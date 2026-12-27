# Mobile · 4e30371

Read AGENTS.md for Expo SDK guidance. Start at src/app/_layout.tsx for providers and index.tsx for routing. Check onboarding.tsx, login.tsx and register.tsx for entry flows. Patient and professional experiences start in patient.tsx and pro.tsx. Search for the visible label within the screen before adding a new route. Reuse src/components/ui.tsx, icons.tsx and platform variants such as app-tabs.web.tsx.

src/providers/auth.tsx coordinates sessions. src/lib/api.ts adds /api/v1 to EXPO_PUBLIC_API_URL, handles bearer tokens and excludes login, register, refresh and logout from automatic refresh. Use a device-reachable origin. Align src/lib/types.ts with backend responses. Inspect location.ts for location behavior and pro-notification-banner.tsx for in-app alerts. Check app.json, eas.json and .github/workflows/android-apk.yml for native packaging changes.

Use npm ci on a clean checkout, npm run start, npm run lint and npm run typecheck. Test cold start, expired token, offline recovery, denied permissions and both roles. For notifications test foreground, background and terminated app taps against the matching backend branch. Expo web alone cannot verify native delivery.
