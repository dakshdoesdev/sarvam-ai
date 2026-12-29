# Recall — agent operating contract

This branch contains the Recall v2 plan, not an implemented v2. Start at [docs/recall-v2/START.md](docs/recall-v2/START.md). The original prototype is at commit f16db4277fcf05b0ef3a3d3b98d13a6d2721c5b8. Preserve main and its hackathon evidence.

## Rules for every coding agent
- Read SPEC.md, ARCHITECTURE.md, SWARM_PLAN.md and your role prompt before editing. Inspect actual files; don't assume proposed paths exist.
- Work in a dedicated git worktree/branch; coordinator owns integration. Do not push to main, submit forms, publish videos, rebase other people's work, or force-push. Report before any irreversible action.
- No keys, real learner data, private chat text, or generated SQLite files in git. Read keys from environment and redact logs. Do not send unauthorized data to a model.
- A model proposes; a user approves. The model never writes the store directly. Preview must not mutate durable memory; stale, expired, replayed, cross-user approvals fail. Never silently downgrade live mode to mock.
- Keep the app local-first until authentication, authorization, deletion and rate-limiting exist. Browser-generated learner IDs are demo identifiers, not authentication.
- Require tests first for critical invariants (red/green TDD). Do not loosen tests to make failures disappear. Report exact commands, output, changed files, commits, blockers and unverified claims.
- Prefer the current Python/SQLite/plain browser stack. No framework migration, vector DB, distributed system or new dependency unless required and approved by the coordinator.
- Use existing authored lessons as deterministic fixtures, clearly labelled. Never claim model generation, memory accuracy, latency, learning impact, or deployment readiness without evidence.

## Review gate
Coordinator checks test output, diffs, schema migrations, security/privacy invariants, and browser recordings before merging into a separate v2 integration branch. Stop on failing tests, a conflicting contract, unexpected data loss, or missing API access. Keep the last working demo runnable.

## Baseline commands
    python3 -m unittest -v
    python3 benchmark.py
    python3 server.py

See the v2 docs for proposed new tests and commands; do not assume they already exist.
