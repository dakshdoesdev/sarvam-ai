# Recall v2 — architecture and technical contract

Status: proposed. Baseline inspection at f16db4277fcf05b0ef3a3d3b98d13a6d2721c5b8. Do not interpret this as an existing implementation.

## Baseline audit
- memory.py mixes strict JSON extraction, HTTP to Sarvam, and SQLite. It currently rejects anything except probability + basics/advanced. It has a single latest level per learner and uses full event history for current state.
- server.py provides one multiplexed /api endpoint and process-local pending previews. A token binds learner, version and text and is checked under a lock; CAS is enforced inside SQLite. Expired proposals are not actively pruned; new previews replace prior ones. The code deletes a valid token before committing; define explicit failed-commit recovery (new preview). Snapshot version is taken before the model call, so a later change makes that proposal stale, which is desirable.
- index.html renders Tutor and Reader in the same page with authored lesson strings and localStorage identity; no independently authenticated consumers. User content is inserted with textContent, preserve this.
- test_memory.py covers approval, isolation, stale versions, parsing, failure without fallback. benchmark.py has three deterministic context sequences, not an LLM benchmark.
- No AGENTS.md in baseline. No dependencies at baseline. Keep existing demo runnable and migration/compatibility explicit.

## Proposed layers
Browser (Tutor / Reader / Inspector) → server.py API → service.py (consent and scope policy) → memory.py (atomic store)
Sarvam adapter (sarvam_client.py) → validated proposal/answer; no store writes by adapter.
`lessons.py` holds authored lesson fixtures. Tests live in separate files. A feature branch may choose alternative module names only if coordinator records the mapping before workers start.

## Vocabulary
- learner_id: validated opaque local demo ID, not auth.
- key: difficulty, response_language, explanation_style.
- topic: probability, programming or global (global is scope, not lesson topic).
- allowed values: difficulty basics/advanced; response_language en/hi/hinglish; explanation_style example_first/formula_first.
- global context is overridden by topic-specific active values for the same key; unrelated scopes are excluded. An explicit topic revoke removes that topic override, allowing a separately approved global value if present; UI explains this. Revoked/superseded source text is not sent to the model.
- learner revision: monotonically increasing lifetime revision for that learner's stream, independent of event count after a future purge. Each event has key, scope, old/new value, action, provenance (source type, original approved text, model/mode, UTC timestamp), revision, and optional undo target.

## Suggested API (single endpoint for MVP)
POST /api JSON; versioned contract agreed by coordinator before workers edit:
- state {user,action:"state"} → {revision,active:[{key,scope,value,revision}],history:[...],mode,configured_model,live_status}
- preview {user,action:"preview",text,topic} → {status:"proposed"|"clarify"|"reject",proposal?:{key,scope,value},previous?:value,token?:opaque,base_revision,mode}
- confirm {user,action:"confirm",token} → state; client-supplied value or scope cannot override the token. Tokens bound to user, normalized proposal, provenance/source mode, base revision and expiry.
- cancel {user,action:"cancel",token} → no durable changes; invalidate only own matching token.
- undo/revoke {user,action:"undo"|"revoke",key,scope,revision} → state; key/scope required, mutation must CAS. Undo appends inverse of latest confirmed mutation for that key/scope, not latest unrelated event. Document repeated-undo behavior. Revoke suppresses active entry; history retained.
- context {user,action:"context",topic} → {revision,topic,memories:[{key,scope,value,revision}],lesson:{id,text,kind:"authored"}}. Reader only uses this response; show source citations. In P1, generated answer accepts question and minimal approved context; distinguish generated output from fixture.
Use stable structured validation errors: invalid_input 400, stale_revision 409, expired_or_replayed 409, provider_unavailable 502. Bound HTTP input size and parse duplicate keys at every layer. Validate types, allowed fields, values, topic/key scope. Keep existing documented legacy SDK or implement tested migration/compatibility bridge; never silently erase the original SQLite database. Back up synthetic fixtures before migration and test restart.

## Invariants
- Preview, context and cancellation do not append durable events or mutate approved values. A failed provider call creates no proposal. No silent mock fallback.
- Approvals use an unpredictable single-use token, server monotonic expiry, per-learner CAS in one DB transaction. Wrong token, stale revision, cross-learner, concurrent duplicate, and tampered proposal fail closed.
- Enforce bounds/expiry cleanup on pending in-memory tokens using clock injection for tests; do not log tokens. Do not expose history from other learners. Keep loopback Host/Origin checks and JSON body size; sanitize all display content.
- SQLite is authoritative. Resolve active state deterministically by keyed latest event, use parameters and transactions, index user/key/scope/revision. Preserve audit semantics and decide explicit schema version/migration.
- Model output is untrusted data. Prompt instructions do not replace strict validation. Send only the entered request for extraction and minimal current approved relevant context for explanation. Do not send full historical transcript. Use timeouts and an explicit live state; provider status and model ID are distinct from a configured key.
- Existing browser random IDs are not auth. Do not expose server beyond localhost. A hosted deployment requires auth, ownership checks, TLS, CSRF strategy, rate limiting, secret management, retention/deletion, and security review.

## Sarvam integration
Keep existing /v2/chat/completions endpoint and sarvam-105b-conversations for conversational extraction unless live tests justify changing. Official docs also describe sarvam-105b for reasoning. Ask for strict typed JSON or clarification; parse and validate locally even if provider supports structured output. Store provenance from the actual extraction, not a later environment setting. Do not embed key in browser. Use official docs:
- https://docs.sarvam.ai/api/token-factory/chat-completions
- https://docs.sarvam.ai/api/token-factory/models/sarvam-105b
- https://docs.sarvam.ai/api/getting-started/supported-languages
- https://docs.sarvam.ai/api/api-guides-tutorials/text-to-speech/how-to/set-the-language
For optional speech, confirm current STT/TTS REST request fields and available voices from the official API before implementation. Current Bulbul docs list bulbul:v4-flash / bulbul:v3; validate model availability in your actual account. Keep synthetic English/Hindi/Hinglish fixtures and typed fallback.

## Proposed repo layout
Keep root memory.py, server.py, index.html, benchmark.py, test_memory.py; add service.py, sarvam_client.py, lessons.py, test_contract.py, test_sarvam.py, tests/e2e/ and eval/ if necessary. Keep project knowledge in docs/recall-v2; write implementation decisions, progress and test evidence under docs/recall-v2/PROGRESS.md on integration branch. Coordinator owns shared files and integration. Tests must be runnable on Python 3.10+ or document any deliberate new requirement.
