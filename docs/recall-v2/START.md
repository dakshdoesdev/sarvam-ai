# Recall v2: start here

## Where we are
Repository: https://github.com/dakshdoesdev/sarvam-ai
Baseline: f16db4277fcf05b0ef3a3d3b98d13a6d2721c5b8. Static audit only; no tests or live calls performed while writing this plan.

Recall currently accepts a Hinglish/English probability difficulty request, extracts basics/advanced with Sarvam, asks the user to confirm, stores versioned events in SQLite, and displays an authored Reader explanation on the same page. This is a strong proof of the consent loop, but not a general memory layer yet.

## Direction
Build an **inspectable, consent-first shared memory layer for multilingual AI apps**. Demonstrate Tutor and Reader as separate consumers of one scoped memory API; make corrections visible, reversible and relevant. Education is the demo domain, not the entire product.

## Read in order
1. [SPEC](./SPEC.md): user journeys, required features and non-goals.
2. [ARCHITECTURE](./ARCHITECTURE.md): contracts, persistence, security and source audit.
3. [SWARM_PLAN](./SWARM_PLAN.md): dependency graph, ownership, gates and branches.
4. [PROMPTS](./PROMPTS.md): copyable coordinator, worker and evaluator prompts.
5. [EVAL_AND_DEMO](./EVAL_AND_DEMO.md): measurements, tests and narrated video.

## Quick start on Linux
    git fetch origin
    git switch -c recall-v2/integration origin/planning/recall-v2-agentic
    python3 -m unittest -v
    python3 benchmark.py

Use your existing authenticated Codex CLI or GitHub Copilot CLI; select a supported cloud model rather than a locally hosted LLM. Do not paste credentials into prompts. Keep live Sarvam API use limited to approved synthetic examples and an explicit credit budget.

Option A: Codex native multi-agent capabilities + git worktrees (simplest).
Option B: install the reviewed am-will/swarms skill with `npx skills add am-will/swarms`; check the current README and Codex config for supported subagents (https://github.com/am-will/swarms). Run its planner first, then parallel-task skill on the agreed plan. Do not install arbitrary skills without reading their instructions.
Option C: use https://github.com/OrchestratorInc/agent-orchestrator if you prefer a graphical shared dashboard and mixed Copilot/Codex workers.
Superpowers (https://github.com/obra/superpowers) is useful for TDD/review. Avoid layering several autonomous orchestrators on the same repository.

## First task
Paste the coordinator prompt in PROMPTS.md into Codex. Have it inspect the actual repository, reproduce baseline results, and return the execution contract before writing code. Then run waves in SWARM_PLAN.md. If the current demo was already submitted, do not replace its evidence; describe v2 as a later iteration unless organizer permissions are verified.

## References for agents
- OpenAI harness engineering: https://openai.com/index/harness-engineering/
- Anthropic long-running agents: https://www.anthropic.com/research/effective-harnesses-for-long-running-agents
- Sarvam Chat API: https://docs.sarvam.ai/api/token-factory/chat-completions
- Existing memory alternatives to study, not duplicate: https://github.com/mem0ai/mem0 and https://github.com/getzep/graphiti
- Video pipeline: https://github.com/crimeacs/product-demo-director and https://github.com/remotion-dev/remotion
