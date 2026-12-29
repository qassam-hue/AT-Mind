# Runbook — AT-Mind

## Deploy (staging)
1. Set env vars (`.env`) on the platform.
2. Run migrations: `alembic upgrade head`.
3. Deploy backend (Docker or platform).
4. Deploy frontend (Vercel).
5. Smoke test: `/health`, register, upload small PDF, evaluate.

## Rollback
- Revert to previous git tag: `git checkout v1.0.0-rc1`.
- Redeploy. DB migrations are forward-only; test rollback on staging first.

## Incident: API down
1. Check `/health` and Sentry.
2. Check DB/Redis connectivity.
3. If AI provider down: switch `AI_PROVIDER`/model via env + restart.
4. If queue stuck: restart worker, clear dead jobs.

## Incident: cost spike
1. Check `analytics/overview` (token_cost).
2. Reduce `MAX_PAGES`, disable expensive model, enable caching.
3. Temporarily disable new evaluations (feature flag).

## Backup
- DB: daily dump (pg_dump) to storage.
- Restore test monthly.
- Keep demo data + video locally for offline demo.

## Secrets rotation
- If a key leaks: revoke immediately, update `.env`, redeploy, audit logs.
