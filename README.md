# Recall · Pip’s Trail

Recall is a voice-first maths learning companion that remembers what helps you learn, with learner and guardian control.

![Recall desktop home showing the Class XII Maths (041) course selector, 6-unit chapter map, and interactive Linear Programming exercise](docs/screenshots/hero-home-1280.png)

> Recall v2 prototype on `main` — the original submitted hackathon v1 release is preserved as the [original v1 release and video](https://github.com/dakshdoesdev/sarvam-ai/releases/tag/hackathon-demo-v1), with the [original submitted source](https://github.com/dakshdoesdev/sarvam-ai/tree/f16db4277fcf05b0ef3a3d3b98d13a6d2721c5b8). Local/private-network prototype only; no production public host or real learning efficacy claim.

| **13** Class XII chapters | **78** deterministic checks | **2** Class X topics | **47** passing tests |
| :---: | :---: | :---: | :---: |
| 6 official CBSE 2026–27 units | Original sample items, 6/chapter | Probability & Grouped mean | Verified offline, zero API calls |

*Coverage represents syllabus-aligned sample checks and partial objectives — not full curriculum coverage or complete mastery.*

---

## Tour

| Class XII Matrices | Call Pip (Class XII) | Me → Adult / Teacher mode | Live dictation consent |
| :---: | :---: | :---: | :---: |
| ![Class XII 2x2 matrix exercise](docs/screenshots/class12-matrices-390.png) | ![Call Pip Class XII entry screen](docs/screenshots/call-entry-c12-360.png) | ![Me & Settings with Adult / Teacher mode entry](docs/screenshots/me-adult-entry-390.png) | ![Explicit saaras:v4 consent card before mic opens](docs/screenshots/adult-live-consent-390.png) |

| Active Call Pip (Desktop) | Interactive Tour |
| :---: | :---: |
| ![Full-viewport Call Pip scene with Pip SVG and controls](docs/screenshots/call-active-1280.png) | ![Animated walkthrough of Recall flows](docs/screenshots/recall-tour.gif) |

---

## What you can do

- **Learn → try → get guided → review later:** Work through original deterministic checks (`fractions.Fraction`, choices, tuples, 2×2 matrices — zero `eval()` or LLM grading) with up to two progressive hints, separate retries, and a 24-hour server-clock review gate across Class X and Class XII (041).
- **Call Pip voice companion:** Turn-based full-viewport voice mode with Pip SVG moods, Web Audio `AnalyserNode` lip sync, toggleable captions, typing fallback, and consented `saaras:v4` live partial captions with editable review before sending (`guardian-send` for student role, `adult-send` for adult role).
- **Adult / Teacher planning (Settings → draft → confirm):** Keeps the student home clean. Open **Me & Settings → Adult / Teacher mode** to pick chapters, set minutes/count/style, dictate or type a draft, preview, explicitly confirm with a one-use token, undo, or reset. A read-only **Today’s assigned plan** banner appears on home only when confirmed for the active course.
- **Consented memory with undo:** Save per-topic explanation preferences (`guided` vs `concise`) with strict JSON schema validation, version history, undo, revoke, and full profile deletion — isolated across grades and topics.

## How Sarvam is used

Recall runs offline with zero API keys and fails closed without silent live-to-mock switching.

- **`sarvam-105b-conversations`:** Strict JSON preference extraction (`topic`/`style`) and optional opt-in second-clue selection between two authored clues.
- **`saaras:v4` (realtime & batch STT):** Server-side WebSocket relay streams 16 kHz mono PCM16 audio for live partial → final captions (Adult Plan dictation and Call Pip) plus turn-based `/listen` fallback; API key stays strictly server-side.
- **`bulbul:v4-flash` (`ritu_en_edtech`):** Synthesizes English (`en-IN`, 24 kHz WAV) on demand and powers 7 pre-authored offline Opus clips (`clips/*.ogg`) for Class X. **Class XII chapters return captions and lesson links only (`has_clip: false`).**

```mermaid
flowchart LR
  B["Browser UI<br/>(HTML/CSS/JS, Web Audio)"] --> S["server.py / phone.py<br/>Exact Host, Origin, X-Recall"]
  S --> M["memory.py<br/>Deterministic grader & prefs"]
  S --> V["voice.py<br/>Router, plans, speech_budget"]
  S --> R["realtime.py<br/>In-memory WSS relay"]
  M & V --> DB[("SQLite<br/>No audio/transcripts")]
  V --> C[("clips/*.ogg<br/>7 Class X Ritu clips")]
  M & V & R -. "optional live + consent" .-> API["Sarvam APIs<br/>105B · saaras:v4 · bulbul:v4-flash"]
```

## Quick start

**Offline mock mode** (Python 3.10+, zero external packages):

```bash
python3 server.py
# Open http://127.0.0.1:8766/ (exact loopback IP required)
```

**Optional private live mode** (adds `websockets==17.4` from [requirements-live.txt](requirements-live.txt) for live STT relay):

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements-live.txt
read -rs -p 'Sarvam API key: ' SARVAM_API_KEY && echo
export SARVAM_API_KEY
.venv/bin/python server.py
```

For optional private Tailscale Serve setups, see unit templates in [ops/](ops/) and [docs/PROJECT_DETAILS.md](docs/PROJECT_DETAILS.md#local-services--private-tailscale-preview-operator-configured). Never expose loopback backends directly or enable Funnel.

**Run tests** (no network calls):

```bash
.venv/bin/python -m unittest discover -v
```

## Scope, privacy & limitations

- **Synthetic local prototype:** No production multi-user auth. Adult / Teacher mode is self-confirmed in-browser. Keep on loopback or owner-only Tailscale Serve.
- **Data hygiene:** Raw answers, preview text, recorded audio, and live transcripts are not saved to SQLite. Browser notes stay in `localStorage`. Live speech is capped at `4/min` and `12/24h` (`speech_budget`); relay caps at `30 s` / `1` stream per session / `2` global.
- **Partial syllabus & testing:** Excluded CBSE old-syllabus topics are omitted and rejected in routing. Tests use synthetic data and fake media devices — no human/child audio, learner efficacy trial, or full screen-reader audit.

## Documentation

- [docs/PROJECT_DETAILS.md](docs/PROJECT_DETAILS.md) — Full Class XII coverage table, extra screenshots, live vs mock matrix, ops templates, walkthrough, privacy, tests, and shipped vs planned
- [DESIGN.md](DESIGN.md) · [MOTION.md](MOTION.md) · [VOICE.md](VOICE.md) · [docs/EVAL.md](docs/EVAL.md) · [docs/V2_PLAN.md](docs/V2_PLAN.md) · [docs/AGENT_TASKS.md](docs/AGENT_TASKS.md)

## Credits

- **Curriculum references (no affiliation or copied pages):** [CBSE Class XII Maths (041) 2026–27](https://cbseacademic.nic.in/web_material/CurriculumMain27/SecPart2/Maths_SecP2_2026-27.pdf#page=7), [NCERT Part I](https://ncert.nic.in/textbook.php?lemh1=1-6), [NCERT Part II](https://ncert.nic.in/textbook.php?lemh2=7-7), [CBSE Class X Unit VII](https://cbseacademic.nic.in/web_material/CurriculumMain27/SecPart1/Maths_SecP1X_2026-27.pdf#page=7), [NCERT Class X Statistics](https://ncert.nic.in/textbook.php?jemh1=13-14), and [NCERT Class X Probability](https://ncert.nic.in/textbook.php?jemh1=14-14).
- **Workflow attribution:** Conceptually adapted from [Learn Anything by Nar](https://github.com/Nar101/learn-anything), © 2026 Nar / 那不然, MIT License (no runtime skill or generated curriculum).
- **Font:** [Nunito](https://github.com/google/fonts/tree/main/ofl/nunito) variable font under SIL OFL 1.1 ([OFL.txt](OFL.txt)).
- **README structure informed by** Oppia, Kolibri, and AnkiDroid (no wording or screenshots copied).
