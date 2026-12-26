# Decisions Log

| # | Date | Decision | Rationale | Owner |
|---|------|----------|-----------|-------|
| 1 | 2026-11-18 | Monolith + Worker (no microservices) | Speed for 4-week MVP | الليدر |
| 2 | 2026-11-18 | Supabase (DB + Storage + Auth) | Reduce DevOps | جنان + صالح |
| 3 | 2026-11-18 | FastAPI + Pydantic v2 | AI lib integration + auto docs | عبد العزيز |
| 4 | 2026-11-18 | Next.js + Tailwind + shadcn | RTL + speed | عبد الرحمن |
| 5 | 2026-11-18 | Two-pass prompt (evidence → grade) | Reduce hallucination | لمى + نورهان |
| 6 | 2026-11-18 | No DWG support in MVP (DXF/PDF only) | Proprietary format | عبد العزيز |
| 7 | 2026-11-18 | No solutions in output (guardrails) | Academic integrity | نورهان |
| 8 | 2026-11-18 | 4-week MVP (extend to 6 if needed) | Capacity planning | الليدر |

## Open decisions (resolve in Week 0 Day 1)
- AI provider primary (benchmark required)
- Auth (Supabase vs JWT)
- Hosting (Vercel+Render vs VPS)
- Number of labs (3 vs 5)
- Retention policy (30 vs 90 days)
