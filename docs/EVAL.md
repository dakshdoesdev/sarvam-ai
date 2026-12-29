# Evaluation gates
Run python -m unittest -v and python benchmark.py. Test first attempts
independently of retries. A spinner with three green wedges of eight accepts
6/16 and 0.375, flags 3/5 as a possible part-to-remainder ratio and gives
no reason for 2/7. Reject zero denominator. Recompute grouped means by hand.
Mock and live extraction must be explicit, fail closed and never grade.
Test cookie separation, CSRF, scope, invalid/stale/replayed tokens, undo,
revoke, deletion, restart and delayed gate with controlled time.
Browser gate — complete diagnostic, request support, retry, confirm a
correction and switch topics. Check fresh practice without hints and refresh.
Report deterministic behavior only. Scores describe a synthetic session,
with no claims of improved retention or educational efficacy.

## Observed on this branch
11 tests passed. Both live synthetic Hinglish previews returned validated
styles and explicit confirmation changed the readback. Browser smoke checked
3/5, hint, 6/16 retry, 5/7, .4 and the fresh 8/11. After reload the concise
style remained. Switching to mean showed no preference. Inputs 7.5, 21, 33
and 39 all passed. Undo, revoke and profile reset passed. Chromium at 390 px
had no horizontal overflow. Deletion used a scripted confirm response.
The review unlock was exercised only with a controlled clock. No real
24-hour follow-up or learner trial took place. Tests use no network service.

## Trail gate
The earlier results describe the pre-trail build. Current gate has 18
unittests. Four red cases before implementation covered clue gating,
choice uniqueness, transfer context and invalid provider selection. Extra
tests cover concurrent changes during clue generation, old prompts and
both five-step paths under a controlled clock. No real 24-hour result.

Chromium walkthroughs at 360×800, 390×844 and 1280×800 completed both
immediate trails, reveal-independent retries, preference preview, confirmation,
undo, settings, notes, reminder, deletion and reload. Browser failures fixed
during review included a numeric attempt ID used instead of item ID, and
a long nickname causing a decorative hill to overflow. Tests also exercised
a blocked storage API, malformed JSON, literal HTML in a note, duplicate
submit, delayed hint response after a tab change, rapid navigation, keyboard
radios, OS reduced motion and 4× CPU throttling (23 distinct transforms).
No physical handset, full screen-reader audit or real learner trial.

After the service update, ops/smoke.py passed against the Tailscale hostname,
including owner, origin and header checks. Separate browser profiles on the
installed services verified answer, clue, retry and reset. The phone route
exposed no Sarvam selector. A single local live request selected a prepared
Hinglish clue after a synthetic wrong answer and a first local clue.

> Historical milestone log above. Current Recall v2 candidate passes 47 offline unit and contract tests; see [PROJECT_DETAILS.md](PROJECT_DETAILS.md) and [../VOICE.md](../VOICE.md).
