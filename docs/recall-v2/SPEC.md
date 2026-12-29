# Recall v2 — product specification (proposed)

## Problem and hypothesis
Preferences evolve. An assistant with a stale or conflicting memory can personalize the wrong way even if the model is capable. A memory layer that proposes updates, records explicit approval, resolves conflicts by scope and version, and explains which memories were used should be more controllable. Test this; do not claim improved learning or unique invention.

## Primary audience
Learners using more than one study tool in English, Hindi or Hinglish; developers who want a reusable local memory SDK. Use synthetic accounts and examples.

## P0 — smallest convincing vertical slice
1. Generalize from probability to two authored domains (probability, programming) with allowlisted typed preferences: difficulty (basics/advanced), response_language (en/hi/hinglish), explanation_style (example_first/formula_first). Scope is either one known topic or global; reject unsupported combinations. Keep schema small and documented.
2. Single candidate proposal per preview. Sarvam interprets input and returns a strictly validated proposal or a safe no-op/clarification. Show source text, current value, proposed value, topic/scope, and confirmation controls. Explicitly support ambiguous, unsafe or unrelated requests by not writing.
3. Versioned memory state per learner; confirm is atomic, single-use, and compare-and-set against version. Cancellation/expiry/replay cannot write. Correction creates new version with provenance; no cross-user read/write.
4. Independent Tutor and Reader routes/views using the same API and SDK. Tutor proposes changes; Reader asks for relevant active context and displays an authored, scoped lesson with memory citations (version/key/scope). Preview leaves Reader unchanged; confirmation changes only the intended topic/key.
5. Memory inspector displays active and historical entries, where a preference came from, per-key undo and revoke. Revoke excludes context but retains history. Explain that undo/revoke are versioned edits and not deletion.
6. Deterministic local fixture mode, visibly marked; successful live Sarvam call has distinct status. A failed live request does not turn into a mock success.

## P1 — differentiation / only after P0 tests pass
- Add a real Sarvam-generated explanation mode, grounded in the retrieved approved preference(s) and an authored problem/answer, with displayed evidence of used memory. Generated text cannot create memory; avoid disclosing old/revoked text. Keep deterministic lesson mode for tests and demos.
- Add optional speech: user initiates mic recording, explicit permission; transcribe with current Sarvam STT API, show/edit transcript, then preview as normal. Bulbul TTS narrates the answer only after user action. Validate REST endpoints/model names from current official docs and never persist audio by default. Provide typed fallback when microphone/API is unavailable.
- Explicit purge of one learner's stored events and in-memory pending proposals; confirmation, test reopening DB, and truthful disclosure that remote provider logs, backups and SQLite remnants are outside logical deletion guarantee. Keep local-only until privacy/security model is upgraded.
- Export a synthetic user memory as JSON with clear provenance and schema version; no auto-sharing.

## P2 — later, only with evidence
- Structured general-purpose memory types, semantic search and temporal reasoning if typed scope runs out of expressivity.
- Authenticated multi-user API, authorization, quotas, deployment, retention, audit of access, migrations and backup/deletion policy.
- Local evaluation against existing memory frameworks; no proposed features are yet implemented.

## Acceptance scenario
Start with fresh learner and empty memory. Teach probability basics in Hinglish; Reader stays unchanged until approve. Teach programming advanced and language preference; verify probability is preserved. Correct probability to advanced; show why Reader selected the latest relevant approved version. Reopen second surface or refresh: persisted answer. Undo probability correction; revoke it; demonstrate that unrelated programming memory still works. Display event timeline and no-memory vs append-only vs versioned context comparison. If live explanation or speech is unverified, omit it from video.

## Non-goals
Building another ChatGPT clone, a full LMS, autonomous memory writes, tracking real users without auth, a vector DB just for marketing, calling multiple model agents on every interactive request, or declaring hackathon judging results. Dev-agent swarms build Recall; runtime Recall should use a small deterministic policy engine around model inference.
