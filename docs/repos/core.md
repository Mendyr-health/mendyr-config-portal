# Core API · main 07bca46

Local Mendyr-Backend tracks main. Remote HEAD at inspection was 1nov (7d3cc34). Use git log --left-right --oneline main...origin/1nov to compare. Android FCM work appears on 1nov. Confirm the intended base before implementing it again.

Read ARCHITECTURE.md, SETUP.md and app/main.py. Trace app/api/v1/api.py → endpoints/<resource>.py and deps.py → app/schemas → app/services → app/repositories and app/models. Check app/db and alembic for constraints and migrations. Keep authorization server-side.

- auth and users handle identity. Check role boundaries, refresh and revoked sessions across three clients.
- services, offers and configs expose catalogue and runtime settings. Trace pricing_service and matching_service before changing booking totals or eligibility.
- bookings and visits cover scheduling and fulfillment. Test concurrent acceptance, invalid transitions and cancellation. Follow payments and webhooks into razorpay_client.py and wallet/payout services for settlement.
- professionals, reviews, addresses, support and query_info own distinct resources. Check admin routes for operator-only views. Trace storage_service to s3_client and notification_service to app/workers/tasks and integrations/push. On origin/1nov inspect NOTIFICATIONS.md and ROLES.md for branch-specific behavior.

Use SETUP.md, make install, make dev, make worker and make beat against local services only. Run uv run ruff check app/ and make test with a test database. Review migration compatibility and worker retries. Inspect .github/workflows before release: user deletion, seeding and migration repair are privileged operations.

## Locate a handler and its tests

Use the [method and handler index](routes.md) before creating an endpoint. Check `app/main.py` for the extra /api auth mount and `app/api/v1/api.py` for registration. A new Python module alone does not expose a route. Follow `app/api/v1/deps.py` and `app/core/permissions.py` for identity and roles. Check ownership as well as role by requesting another synthetic user’s resource.

| Change | Trace from app/api/v1/endpoints | Regression to cover |
|---|---|---|
| Patient quote or booking | bookings.py → schemas/booking.py → services/booking_service.py quote, create_booking and transition_status → repositories/booking_repo.py | Compare quote and persisted total for the same coupon. Check an address owned by another account, a repeated cancel and invalid transitions. |
| Session renewal | auth.py → services/auth_service.py login, _issue_pair, refresh and logout | Test an expired access token, rejected refresh and logout. Verify the response shape expected by each caller. |
| App defaults | On 1nov follow configs.py → services/config_service.py and core/config_registry.py | Compare registry, by-key write and /configs/app/active. Check the default, override, disabled value and reset. Inspect main separately for basic CRUD. |
| Operator reporting | query_info.py → services/query_info_service.py → run_query_info route in query_info.py | Verify page boundaries, authorized roles and output columns against console queryInfoApi. |
| Delayed booking work | workers/celery_app.py → workers/tasks/matching.py, reminders.py, notifications.py or payouts.py | Simulate redelivery and stale state after cancellation. Check that retries cannot charge or notify twice. |

### Before porting a missing endpoint

Run these in the backend. The comparison reads remote tracking refs without switching branches.

```sh
git fetch origin
git diff origin/main origin/1nov -- app/api/v1/endpoints/bookings.py
git show origin/1nov:app/core/config_registry.py
uv run pytest tests/unit/test_pricing_service.py tests/integration/test_health.py
```

At this snapshot main has pricing and health tests. Neither exercises the full booking lifecycle. Add focused coverage for the transition or request you change. Inspect the migration chain under alembic for schema changes. Include a compatibility plan for existing rows, older app versions and queued tasks.
