# Core API · main 07bca46

Local Mendyr-Backend tracks main. Remote HEAD at inspection was 1nov (7d3cc34). Use git log --left-right --oneline main...origin/1nov to compare. Android FCM work appears on 1nov. Confirm the intended base before implementing it again.

Read ARCHITECTURE.md, SETUP.md and app/main.py. Trace app/api/v1/api.py → endpoints/<resource>.py and deps.py → app/schemas → app/services → app/repositories and app/models. Check app/db and alembic for constraints and migrations. Keep authorization server-side.

- auth and users handle identity. Check role boundaries, refresh and revoked sessions across three clients.
- services, offers and configs expose catalogue and runtime settings. Trace pricing_service and matching_service before changing booking totals or eligibility.
- bookings and visits cover scheduling and fulfillment. Test concurrent acceptance, invalid transitions and cancellation. Follow payments and webhooks into razorpay_client.py and wallet/payout services for settlement.
- professionals, reviews, addresses, support and query_info own distinct resources. Check admin routes for operator-only views. Trace storage_service to s3_client and notification_service to app/workers/tasks and integrations/push. On origin/1nov inspect NOTIFICATIONS.md and ROLES.md for branch-specific behavior.

Use SETUP.md, make install, make dev, make worker and make beat against local services only. Run uv run ruff check app/ and make test with a test database. Review migration compatibility and worker retries. Inspect .github/workflows before release: user deletion, seeding and migration repair are privileged operations.
