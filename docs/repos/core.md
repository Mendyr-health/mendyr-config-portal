# Core API · main 07bca46

## Architecture and tech stack

The main branch groups the HTTP API, domain services, persistence and background jobs in one Python project. Compose runs the API, worker and scheduler as separate processes. The versions below are dependency lower bounds from pyproject.toml or image tags from docker-compose.yml. Consult uv.lock for exact Python resolutions.

| Layer | Technologies | How to trace it |
|---|---|---|
| HTTP | Python ≥3.11, FastAPI ≥0.115, Uvicorn ≥0.32, Gunicorn ≥23 | app/main.py constructs the ASGI app and lifespan. Check CORS, trusted hosts, request context and response wrapping before altering a global response. |
| Validation | Pydantic ≥2.9 and pydantic-settings ≥2.6 | app/core/config.py loads settings. Compare request and response schemas with the actual OpenAPI for the deployed branch. |
| Persistence | PostgreSQL 16 with PostGIS 3.4 in Compose, SQLAlchemy asyncio ≥2.0.35, asyncpg, psycopg and Alembic | app/db/session.py supplies sessions. Inspect models and repositories for constraints and relationships. Check spatial types, coordinates and distance units when changing matching. |
| Background work | Redis 7 Alpine, Celery ≥5.4 | app/workers/celery_app.py reads broker and result backend settings. Beat schedules jobs and workers execute them. Confirm the configured broker and result store independently. |
| Identity and protection | PyJWT, Passlib/bcrypt, Argon2, cryptography and SlowAPI | Trace app/core/security.py, rate_limit.py, permissions.py and the actual service call. A listed hashing library alone does not identify the active algorithm. |
| External systems | HTTPX, boto3, Razorpay SDK, maps, SMS and push adapters | app/integrations contains the provider boundaries. Use fakes for delivery, object storage and payment calls when testing locally. |
| Diagnostics | structlog, Sentry SDK and Prometheus FastAPI Instrumentator | Correlate request context with worker logs. app/main.py exposes /metrics. Avoid putting personal data into metric labels or trace samples. |

### Transaction and process boundaries

A request enters middleware, then route dependencies resolve the user and database session. The handler validates input, calls a service and returns a schema. ResponseEnvelopeMiddleware can change the final JSON viewed by clients. Compare both the handler return and the actual HTTP response when diagnosing nested data.

The session dependency commits on successful completion and rolls back on failure. Inspect explicit service commits and flushes before moving a write. A task sent before a transaction commits may read stale data. Check visibility from a separate session and test a rollback with a mocked external provider. Database rollback cannot undo an already delivered notification or payment.

For a scheduled task that never runs, check the beat schedule, task registration, broker connectivity, worker consumption and final database effect in order. For duplicate delivery, replay the same synthetic event and verify the business effect occurs only once. Keep API and worker versions compatible while jobs remain queued.

## Feature entry points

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

## Naming examples

Follow `endpoints/bookings.py` for plural resource modules, `services/booking_service.py` for a domain service and `repositories/booking_repo.py` for persistence. Use `BookingService`, `create_booking`, `BookingCreateIn` and `BookingRead` for the class, method, input and output. Preserve `booking_id` in path parameters. Name a new test `test_cancel_rejects_unowned_booking` in `tests/unit/test_booking_service.py` if it exercises the isolated service. Use a descriptive migration slug such as `add_booking_cancel_reason` with the generated Alembic revision ID.

| Artifact | Example |
|---|---|
| Branch | `fix/reject-unowned-booking` |
| Commit | `test(bookings): cover cancellation by another patient` |
| PR title | `fix(bookings): enforce ownership before cancellation` |

## Public website configuration

On `1nov`, `app/core/config_registry.py` defines `WebsiteConfig` for `app.website`. The portal uses `PUT /api/v1/configs/by-key/app.website` with an admin account. The public site reads `GET /api/v1/configs/app?platform=web`. Only publish public copy. Existing config storage handles overrides without a migration. Check defaults, rejected links, saved overrides and reset with `tests/integration/test_premium_rules.py -k public_website_config` against a disposable local test database.
