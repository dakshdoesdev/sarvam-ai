![Recall — five probability puzzles with Pip](cover.svg)

# Learn probability with Pip

Try five short Class 10 maths puzzles. Ask for a clue, check the reasoning and save your notes. Each puzzle records whether you used help on the first successful visit.

**Offline** — download [Recall.html](Recall.html) and open it in a browser with local storage. Notes, progress and nickname stay in that browser profile. Reminders appear only on the open trail.

**Sarvam hints** — set SARVAM_API_KEY on your server, run `python3 trail.py` and visit http://127.0.0.1:8765/trail. Each optional request sends a fixed lesson cue and can use credits. Regular hints work offline. Grading uses fixed answers. Live hints are experimental.

Inspired by [Learn Anything by Nar](https://github.com/Nar101/learn-anything), the trail distinguishes guided and solo practice. Solve puzzle five independently for the first time at least 24 hours after puzzle four to earn the recall label. These fixed questions cannot establish long-term mastery. The full skill is not installed.

[Design swarm prompts](DESIGN.md) · The original memory demo remains at / with separate data.

# Recall · A memory you can correct

A learner who struggled with probability last week might want formulas today.
Recall gives Tutor and Reader a shared, inspectable record of what the learner
currently wants. Sarvam 105B interprets a Hinglish request. Only the learner
can approve the proposed change through the demo.

## Run locally

Python 3.10+ with SQLite, no packages. From the repository root run
`python3 server.py` and open http://127.0.0.1:8765 in a modern browser.
With no SARVAM_API_KEY the **Offline mock** uses the last literal basics or
advanced keyword in a probability request. Use the two sample buttons.

For live mode, stop the server, then in Bash run

```bash
read -rs -p 'Sarvam key ' SARVAM_API_KEY
export SARVAM_API_KEY
python3 server.py
```

The server reads the environment directly. It does not load .env files.
The Live badge indicates a configured key. A successful preview verifies
connectivity. A failed live call never falls back to mock.

## Two-minute walkthrough

- **0–20s** Open a fresh browser profile. Reader starts with an unsolved coin problem.
  Explain why old preferences can conflict with new requests.
- **20–45s** In Tutor preview “probability samajh nahi aati, basics se samjhao”.
  Point out the inferred level and unchanged Reader. Confirm and show the four outcomes.
- **45–75s** Click Try a correction, preview and confirm advanced. Reader now uses
  the binomial formula. Refresh to show persistence.
- **75–105s** Expand history if needed. Point out the original words, source,
  version and UTC time. Undo to recover basics. Revoke to clear the active preference.
- **105–120s** Show the comparison below. One current answer guides both surfaces,
  while the learner can still inspect and reverse the decision.

## How it works

[Chat Completions](https://docs.sarvam.ai/api/token-factory/chat-completions)
receives the fixed classification prompt and only the entered text on preview.
The backend calls sarvam-105b-conversations with a 20-second socket timeout.
It accepts exactly topic=probability and level=basics or advanced. Unknown
fields, duplicate keys, invalid JSON and unsupported values fail validation.

A five-minute single-use preview token binds the proposal to a learner and
version. Confirmation appends a SQLite event inside a write transaction.
A stale version fails. Undo appends the state before the latest event, so
a second undo redoes that change. Revoke appends an empty preference.
Reader renders local, authored explanations from the latest level.
Tutor and Reader are two surfaces in one page, served by one process.

### Python SDK

```python
from memory import Memory

store = Memory("example.sqlite")
learner = "demo"
version = len(store.history(learner))
# Trusted caller, after explicit approval
store.change(learner, version, "confirm", "basics", reason="Start simple")
print(store.current(learner))
store.change(learner, version + 1, "undo")
```

## Reproduce the comparison

Run `python3 -m unittest -v` and `python3 benchmark.py`. Each scenario starts
empty. The table shows the context returned after confirmed inputs. The
append-only baseline passes the entire list without resolving conflicts.

| Input sequence | Off | Append-only | Versioned |
| --- | --- | --- | --- |
| basics | empty | basics | basics |
| basics → advanced | empty | basics, advanced | advanced |
| advanced → basics | empty | advanced, basics | basics |

This measures deterministic context selection only. No model accuracy,
latency or learning outcomes are inferred. Automated tests use no API credits.

## Limits and privacy

Synthetic text only. One topic and two levels. The model may misread intent.
The browser stores a random learner ID locally. IDs scope records but provide
no authentication. Anyone with that ID and local access can use the API.
SQLite keeps confirmed text in plaintext, including revoked history. Pending
previews are in process memory and may remain there after expiry until replaced
or restarted. Reload other tabs to refresh. Keep the service on loopback.
A hosted version would need authentication, deletion controls and rate limits.

## Submission checklist

- [ ] Verify the public repository and README from a signed-out browser.
- [ ] Record the live walkthrough and verify the shared video link.
- [ ] Include the Sarvam product, repository and video in the
  [organizer form](https://tally.so/r/GeLR4p) before 11:59 PM IST.
- [ ] Save the submission receipt. Hosted demo optional.
