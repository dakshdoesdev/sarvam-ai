# Evaluation and demo playbook

## Evaluation before presentation
Baseline (existing, not rerun during this plan): `python3 -m unittest -v`, `python3 benchmark.py`. Save test output from the actual run. New evaluation files/commands below are targets, not existing files.

### Deterministic context benchmark
Compare three policies on identical synthetic sequences and query topic:
1. Off: no preference context.
2. Append-only: return all confirmed preference events, including stale/conflicting ones; define whether it includes unrelated scopes and keep that definition visible.
3. Recall: latest approved relevant active values, per-key scope precedence, no stale/revoked values.
For every scenario record expected gold context, actual context, exact-match, stale count, irrelevant count, missing count. Include source revision and action history; show denominators. Scenarios: empty, one preference, correction both directions, unrelated scope, two keys, global override, revoke fallback, undo, rejected preview, expired/stale/duplicate confirm, separate learners and reload. Report the deterministic policy behavior only, not downstream model quality.

### Optional live model extraction evaluation
Create held-out synthetic labeled English/Hindi/Hinglish requests (e.g. 10 per language category, with clear/ambiguous/out-of-domain cases); freeze labels before running. Report exact allowed proposal match, rejection/clarification quality, parse failure rate, p50/p95 latency only with sample sizes, provider errors and cost if actual cost is known. Distinguish prompts used for development from held-out tests. Do not imply language coverage beyond tested examples. Live run requires explicit credential and credit approval; use environment key and never save raw secrets. A failed API request remains a failure.

### Release evidence checklist
- [ ] Existing suite plus added unit/contract tests pass (exact command and output).
- [ ] Temporary DB migration/persistence and concurrent approval tests pass.
- [ ] Browser walkthrough with synthetic users at desktop/mobile; verify visual states after each action.
- [ ] Inspect outgoing payload contract; no history, secrets or unrelated scope in inference.
- [ ] Confirm local binding, no real accounts, privacy caveats in README.
- [ ] Actual live Sarvam preview status verified, or label offline mode and omit live claims.
- [ ] README contains reproducible setup, limitations, benchmark definitions, and only implemented features.
- [ ] Keep submitted original evidence unchanged unless organizer permits updating it.

## 90-second narrated demo outline (adapt to actual evidence)
| Time | Real shot | Draft narration |
| --- | --- | --- |
| 0–10s | Two different learning surfaces and one empty memory inspector | "AI remembers what we said yesterday. But what happens when our preferences change? Recall gives users control over what their learning tools remember." |
| 10–25s | Enter Hinglish probability basics request; show unsaved preview | "Sarvam interprets this request into a typed preference. Before anything is saved, the learner can inspect the proposed update." |
| 25–38s | Confirm → Reader changes; show approved source/version | "After approval, the Reader uses the relevant memory. Both tools share one record, with the source and version visible." |
| 38–53s | Correct difficulty; approve, show prior event and current active state | "When the learner is ready for advanced formulas, they can correct the earlier choice rather than carrying conflicting instructions." |
| 53–65s | Show second topic isolation if implemented; otherwise reload and timeline | "Recall selects the current preference for this task. The older choice is not silently treated as current." |
| 65–78s | Undo and revoke; show history and active context | "Changes are reversible. Revoking clears the active preference while preserving its audit history. It is not permanent deletion." |
| 78–90s | Real benchmark results and verified repo URL | "Recall separates model interpretation from user-controlled memory. Here's the reproducible context-policy comparison and the open-source implementation." |

This wording can also be adapted to the baseline with one topic and two levels; don't imply two independent apps unless implemented—the baseline has two surfaces in one page. If live model call was not tested, say "Offline fixture mode illustrates..." instead of "Sarvam interprets this request". If benchmark or second topic is not verified, omit the claim, not the qualification.

## Video workflow
1. Get the actual app running locally; use synthetic profiles, clean initial DB and fixed window dimensions.
2. Review Product Demo Director's source and SKILL.md (https://github.com/crimeacs/product-demo-director). Setup in separate directory; it requires Python, Node and FFmpeg; capture support uses Playwright. Use a local recording or browser capture, avoid public/private account data. Remotion is useful for motion graphics; actual footage proves functionality.
3. Generate narration from the approved script using native Sarvam TTS when enabled (verify supported voice/language/model and budget); or record a human voice. This is narration, not music. If adding original music, use a permitted original source and keep it quieter than speech; do not copy recognizable copyrighted melodies.
4. Render final MP4, export separate narration/captions and preserve editable project. Verify:
    ffprobe -v error -show_entries stream=codec_type,codec_name,duration -of json demo.mp4
   Must contain audio and video streams, reasonable duration match, clear speech, captions matching actual speech, no clips/overlaps or secret leakage; watch entirely before delivery. Optional original audio must not obscure narration.
5. Record evidence: baseline/feature commit SHA, actual run status, test results, capture date, output paths. Do not claim a submitted/hosted result unless verified. Ask before replacing existing hackathon submission; if a deadline is past, label the output a post-hackathon iteration.
