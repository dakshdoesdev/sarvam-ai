# Dependency-aware implementation swarm

Do not spawn all agents into one working directory. Use the Codex/Copilot cloud model already licensed. Keep hardware demands low: initially at most 3 workers plus coordinator; each worker owns a worktree and small task. Agents do not share writable SQLite test files or ports. Review permission before any live API use or public release.

## Setup
From the planned integration branch after baseline tests:
    git worktree add ../recall-core -b recall-v2/core
    git worktree add ../recall-provider -b recall-v2/provider
    git worktree add ../recall-contract-tests -b recall-v2/contract-tests

Create later worktrees from the verified integration HEAD (not stale baseline). Coordinator merges reviewed commits only; if a task depends on another, wait for its verified contract and merge. Prefer separate commits, clean status and no force pushes. Keep each agent in its own terminal/session. Use separate temporary DB and configurable ports in tests.

## Waves (dependency DAG)
| Task | Owner | Dependencies | Owned paths | Deliverable / gate |
| --- | --- | --- | --- | --- |
| W0-A Audit and freeze | Coordinator | none | docs/recall-v2/PROGRESS.md, contract decision | baseline test output, benchmark, agreed schema/SDK/API and migration; no unverified claims |
| W1-A Memory | Core worker | W0-A | memory.py, new migration code, test_core.py | keyed scope, atomic revision, reversible actions, isolation, reopen/migration tests |
| W1-B Provider | Sarvam worker | W0-A | sarvam_client.py, test_sarvam.py, fixtures owned by provider | strict extraction, no-op/clarify, timeout/offline behavior; mocked tests |
| W1-C Contract eval | QA worker | W0-A | test_contract.py, eval/cases.json | executable red tests or contract fixtures, no production edits |
| W2-A Consent/HTTP | Coordinator or dedicated API worker | W1-A/B/C reviewed | server.py, service.py, test_service.py | token lifecycle, provenance binding, API validation, concurrency, state/context; all contract tests green |
| W2-B Lessons | UI/lesson worker | W0-A and frozen context contract | lessons.py, test_lessons.py | two-topic authored fixture with exact answers, scoped selection, accessible language labels |
| W3-A Product UI | UI worker | W2-A/B | index.html, any UI assets | independent views, diff and timeline, explicit consent, loading/errors, mobile/keyboard |
| W3-B Eval | QA worker | W2-A | benchmark.py, eval/run.py, eval/fixtures/* | deterministic comparison, held-out extraction matrix, reproducible metrics |
| W4-A Independent review | Reviewer | W3-A/B | review notes only | code diff and threat review, browser tests, regression, blocked findings |
| W4-B Integration fixes | Coordinator | W4-A | only reviewed patches | full P0 gate, reproduce demo, README accurately states what works |
| W5-A optional v2+ | Coordinator delegates | P0 green | separate paths/branches | generated explanation, speech or deletion one at a time; tests and explicit consent |
| W6-A demo | Video worker | P0 green and chosen P1 verified | docs/demo*, separate artifacts | real footage, accurate narration, captions and audio verification |

Wave 1 parallelizes 3 independent tasks. Wave 2 API joins dependencies; lesson worker can run independently if schema frozen. Do not parallelize edits to server.py or memory.py. Merge in dependency order; if interface changes, coordinator updates docs and notifies all dependent agents.

## Model routing
Use a capable cloud reasoning/coding model chosen from your authenticated CLI for coordinator, core, API and reviewer. Use a faster cloud coding model for contained UI, fixtures, docs and test writing if available. Exact model names vary by subscription and CLI; list/select supported models, don't hard-code guesses. Sarvam is the product inference provider; it need not be the coding model. Limit agent concurrency and provider budget.

## Verification / handoff protocol
Every worker responds:
- Task and base commit / worktree
- Changed paths and commit SHA
- Implementation summary and contract changes (if any, stop for approval)
- Commands run, exit codes, relevant output and failing cases
- Unverified areas, risks and exact next action
- No secrets or raw real learner data

Coordinator records each task as planned / active / blocked / reviewed / verified. After each merge rerun affected tests plus full unit suite. A task is never verified because an agent says so. Review diffs, run tests independently, validate browser flow and inspect actual evidence. Keep a clean, runnable integration branch at checkpoints.

## Optional Ralph-style iteration
Loop over the first unverified task only, with explicit budget, max iterations and timeout, fresh context, structured progress and a separate evaluator. Stop when tests and acceptance gates pass or budget/blocked state is reached. Never loop provisioning, pushes, publishing, live APIs or irreversible actions. Do not merge or submit automatically.

## End-of-day gate
P0 demonstrable without network or key; live Sarvam smoke verified separately if possible; regressions tested; no leaked keys; app bound to localhost; baseline preserved. If deadline is near, ship only verified P0 changes and avoid broad architecture rewrites.
