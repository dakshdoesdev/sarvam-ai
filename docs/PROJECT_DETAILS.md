# Recall · Project Details

Supporting technical reference for the Recall v2 prototype published on `main` (the original submitted hackathon v1 release is preserved under tag `hackathon-demo-v1`; local/private-network prototype only with no production public host or real learning efficacy claim).

For the product overview, see [../README.md](../README.md).

---

## Class 12 Maths (041) Coverage

Aligned to the official **2026–27 CBSE Class XII Mathematics (Code 041)** syllabus ([PDF `#page=7`](https://cbseacademic.nic.in/web_material/CurriculumMain27/SecPart2/Maths_SecP2_2026-27.pdf#page=7)) and NCERT [Part I (`lemh1=1-6`)](https://ncert.nic.in/textbook.php?lemh1=1-6) / [Part II (`lemh2=7-7`)](https://ncert.nic.in/textbook.php?lemh2=7-7). **Unit weights only — CBSE specifies no chapter-wise weightage.**

| Unit | Title | Marks | Chapters | Checks (Diag / Prac / Trans / Rev) | Status |
| :--- | :--- | :---: | :--- | :---: | :--- |
| I | Relations and Functions | 8 | Ch 1 Relations & Functions, Ch 2 Inverse Trig | 2 × 6 = 12 | Partial (proofs/graphs next) |
| II | Algebra | 10 | Ch 3 Matrices, Ch 4 Determinants | 2 × 6 = 12 | Partial (uniqueness/3×3 word next) |
| III | Calculus | 35 | Ch 5 Continuity & Diff., Ch 6 App. of Derivatives, Ch 7 Integrals, Ch 8 App. of Integrals, Ch 9 Diff. Equations | 5 × 6 = 30 | Partial (full families/drills next) |
| IV | Vectors & 3D Geometry | 14 | Ch 10 Vector Algebra, Ch 11 3D Geometry | 2 × 6 = 12 | Partial (proofs/conversions next) |
| V | Linear Programming | 5 | Ch 12 Linear Programming | 6 | Partial (manual plotting next) |
| VI | Probability | 8 | Ch 13 Conditional Prob. & Bayes | 6 | Partial (3-branch Bayes next) |
| | **Total** | **80 theory + 20 internal** | **13 chapters** | **78 unique deterministic items** | **Sample checks — not full mastery** |

Explicitly excluded old-syllabus topics (tangents/normals, approximations, definite integral limit-of-sum, planes/coplanar lines, scalar triple product, LPP formulation, random variables/mean/variance, binomial distribution, elementary row/column ops, MVT) are omitted from exercises and rejected honestly in Call Pip routing.

Class X remains available alongside Class XII with **2 topics** (`probability` and `mean`, `P1–P5` / `M1–M5`, 10 deterministic items total).

---

## Additional Screenshots

All captures are from the local build with synthetic profiles on `127.0.0.1` (no QR codes, private hostnames, personal data, or simulated product screens).

| Clean Student Home (390 px) | Home w/ Assigned Plan (390 px) | Me → Adult / Teacher mode (390 px) |
| :---: | :---: | :---: |
| ![Clean learner-facing mobile home with Class 10 / 12 switcher and no adult card](screenshots/home-390.png) | ![Compact read-only Today's assigned plan banner shown only when confirmed for selected course](screenshots/home-with-plan-390.png) | ![Me & Settings panel with Adult / Teacher mode entry and honest no-login notice](screenshots/me-adult-entry-390.png) |

| Class 12 Matrices Sheet (390 px) | Class 12 Library (390 px) | Call Pip Class 12 (360 px) |
| :---: | :---: | :---: |
| ![Bracketed 2x2 matrix diagram and structured entry grid](screenshots/class12-matrices-390.png) | ![Original explanation, worked example, and covered vs coming-next objectives](screenshots/class12-library-390.png) | ![Call Pip entry screen showing Class 12 Maths (041) and chapter pill](screenshots/call-entry-c12-360.png) |

| Full 13-Chapter Map (390 px) | Bootstrap Splash (1280 px) | Live Dictation Consent (390 px) |
| :---: | :---: | :---: |
| ![All 13 chapters grouped under the 6 official CBSE 2026-27 units with unit weights](screenshots/class12-map-390.png) | ![Bootstrap splash screen with original Pip SVG and loading bar](screenshots/splash-1280.png) | ![Adult Plan explicit saaras:v4 consent card before microphone opens](screenshots/adult-live-consent-390.png) |

---

## Detailed Features

- **Class 10 & Class 12 course selector + clean student home**: Switch between **Class 10 · Maths** (legacy `probability`/`mean`, `P1–P5`/`M1–M5` preserved) and **Class 12 · Maths (041)** (`c12-ch01`..`c12-ch13`, `C12-XX-QY`). The student home stays clean and learner-facing — **no adult editing or live-dictation card** occupies landing space. A compact read-only **Today’s assigned plan** banner with **Start/Continue →** appears **only** when a confirmed active plan applies to the selected course.
- **Interactive Class 12 exercises & original SVG diagrams**: 6 original checks per chapter (3 diagnostic with up to 2 progressive hints and retry, 1 independent practice, 1 changed-context transfer, 1 unseen 24-hour review). Safe deterministic Python grading (`fractions.Fraction`, fixed choice IDs, structured tuples, 2×2 matrices) — zero `eval()`, zero symbolic parser, zero LLM grading.
- **Adult / Teacher mode inside Me & Settings**: Open **Me & Settings → Adult / Teacher mode** (`self-confirmed, no separate authenticated teacher account`) to choose course, pick/reorder supported chapters showing real readiness (`Not measured yet` vs actual attempts), set minutes/count/style, dictate via consented `saaras:v4` live streaming or type, preview, explicitly confirm, undo, or reset. Confirmed plans persist across updates and grade switches.
- **Cross-grade isolation & server-backed progress**: Class X `probability` and Class XII `c12-ch13` never share attempts, preferences, or browser `localStorage` notes. Chapter tiles show real SQLite counts and `Ready`/`Partial` status with honest `covered` vs `coming_next` objectives in **Library**.
- **Call Pip full-viewport voice mode**: Turn-based voice buddy with original layered SVG Pip expressions (`idle`, `listening`, `think`, `speaking`, `puzzled`, `encourage`, `cheer`). Mouth movement tracks the real Web Audio `AnalyserNode` volume envelope only while audio actually plays. Includes toggleable captions, in-memory transcript sheet, typing fallback, mute, replay, explicit consent before microphone access, and `saaras:v4` live partial captions with editable review (`guardian-send` consent for student role; `adult-send` for adult role).
- **Adult Plan preview & confirm workflow**: Parents, teachers, or tutors set minutes, teaching style (`visual`, `guided`, `concise`), and up to 4 remaining questions for Class X (or up to 12 for Class XII) across supported topics only. Edits invalidate previews; confirmation requires an explicit one-use token and never alters student scores, notes, or attempts. Supports undo and reset.
- **Real `saaras:v4` live dictation partials**: Server-side WebSocket relay (`realtime.py`) streams 16 kHz mono PCM16 audio to Sarvam Realtime STT while keeping the API key off the browser. Displays visually separated **Finalized** and **Partial · updating** indicators live inside the editable textarea; requires explicit consent, caps at 30 seconds, and offers typing or batch recording fallback on error.
- **Ritu tutor voice (`bulbul:v4-flash`) + offline clips**: Live speech requests and all 7 pre-authored `clips/*.ogg` assets (`probability`, `mean`, `complement`, `retry`, `cheer`, `count`, `weight`) use Sarvam `bulbul:v4-flash` with speaker `ritu_en_edtech` (`en-IN`, 24 kHz WAV, `pace: 0.97`). Built-in Opus `.ogg` clips play offline with zero provider calls. Class XII chapters return captions and lesson links only (`has_clip: false`).
- **Consented preference memory (`sarvam-105b-conversations`)**: From **Me**, preview how explanations should appear (`guided` step-by-step vs `concise` short recap). Strict JSON schema validation accepts only `topic` and `style`; preferences stay isolated per topic with version history, undo, and revoke. Optional second-clue selector sends only two authored clue choices and IDs.
- **Local notes & 24-hour later recall**: Browser-only notes (`localStorage`), optional made-up nickname, and gentle in-page reminder (no push notifications). A later recall item unlocks 24 hours after completing the preceding step using the server clock.
- **Honest bootstrap splash & skeleton loading**: Brief Pip splash runs only on initial bootstrap with zero forced sleep delay and includes error/retry handling. Layout-matching skeleton states appear only after a `120 ms` threshold on real async fetches to prevent flicker on fast local responses, with `aria-busy`, polite `role="status"`, **Cancel**, **Retry**, and disabled shimmer/bounce under `prefers-reduced-motion: reduce`.

---

## Live vs Offline Mock Matrix

Recall runs cleanly without any API key and fails closed instead of silently switching between live and mock modes.

| Capability | Offline mock (no `SARVAM_API_KEY` or HTTP preview) | Local live / Private HTTPS live (`SARVAM_API_KEY` set) |
| :--- | :--- | :--- |
| Student trails, grading, clues, retries, 24h clock | Full (deterministic Python) | Full (deterministic Python) |
| Built-in Ritu tutor voice clips (`clips/*.ogg`) | Full (7 local Class X Opus clips) | Full (7 local Class X Opus clips; Class XII captions/links only) |
| Style preference preview (**Me**) | Local keyword check only | `sarvam-105b-conversations` (strict JSON `topic`/`style`) |
| Optional second-clue selector | Hidden | Explicit opt-in (`sarvam-105b-conversations`, two clue IDs only) |
| Call Pip microphone & batch STT (`/listen`) | Disabled; typed chat & clips work | `saaras:v4` after explicit consent + **Send audio to transcribe** |
| Live transcription relay (`/live/*`) | Disabled; shows typed planning/input fallback | `saaras:v4` realtime WebSocket relay (`websockets==17.4` in `.venv`) |
| Natural TTS on demand (`/voice` `speak`) | Disabled; returns HTTP `400` | `bulbul:v4-flash` / `ritu_en_edtech` (`en-IN`, 24 kHz WAV) |

> The `Live` badge means `SARVAM_API_KEY` is configured on the server; only a successful live request proves upstream connectivity.

---

## Local Services & Private Tailscale Preview (Operator-Configured)

Unit templates live under [../ops/](../ops/) for running isolated local, HTTP mock-fallback, and private Tailscale HTTPS services:

- `recall-local.service`: loopback `127.0.0.1:8766` with optional live env file.
- `recall-phone.service`: loopback Serve backend `127.0.0.1:18766`, **mock-only** (`SARVAM_API_KEY` stripped) on system Python.
- `recall-https.service`: loopback Serve backend `127.0.0.1:18768` with `RECALL_HTTPS=1` (`__Host-recallvoice` `Secure; HttpOnly; SameSite=Strict` cookie) using `.venv/bin/python`.

Configure `tailscale serve` on your own tailnet with operator-chosen hostname and ports; never expose loopback backends directly or enable Funnel. `phone.py` discovers the Tailscale owner login and DNS hostname dynamically at startup—restart the service after changing Tailscale accounts or machine names.

---

## Walkthrough

### For students

1. Open **Recall**, see the brief Pip splash during initial load, and switch between **Class 10 · Maths** and **Class 12 · Maths (041)** from the header selector.
2. Tap **Start trail →** (or **Call Pip** / **Study**). On Class X Probability puzzle 1, try `3/5` to trigger a possible-pattern note, ask Pip for a clue, and retry with `6/16`.
3. Continue through diagnostics, practice, and transfer. The **Later recall** step unlocks 24 hours later on the server clock.
4. Use **Library** for worked ideas, official NCERT links, and (on Class X) linked Hindi videos; use **Notes** for browser-local notes; use **Me** to test preference previews (`Mujhe steps mein samjhao` / `Ab short explanation chahiye`), inspect version history, undo/revoke, or delete the local profile.

### For adults / teachers

1. Open **Me & Settings → Adult / Teacher mode** (student home stays clean; a read-only **Today’s assigned plan** banner appears on home only after a plan is confirmed for that course).
2. Choose course and supported chapters, optionally dictate (after reading and confirming the `saaras:v4` consent card) or type a request—for example:
   `10 minutes probability, 5 minutes grouped mean, visual example then two no-hint questions, optional tomorrow review`
3. Click **Preview plan**, review the assigned counts, then click **I’m the adult · Confirm plan**.
4. Return via **← Back to student view** to verify the read-only banner. Undo or reset anytime inside Adult / Teacher mode.

---

## Privacy, Security & Limitations

- **Curriculum scope**: Concept references only for CBSE Class X Unit VII, CBSE Class XII Mathematics (Code 041, 2026–27), and NCERT Statistics, Probability, Part I, and Part II. No textbook pages, exercise text, or official affiliation.
- **Sessions & auth**: Random local session cookie (`recall2` on HTTP, `__Host-recallvoice` `Secure` on HTTPS proxy; `HttpOnly`, `SameSite=Strict`, 30 days). Local HTTP is not production multi-user authentication; other services on the same host could receive cookies. Keep on trusted loopback or owner-only Tailscale Serve (never expose backends publicly or enable Funnel).
- **No personal data or audio retention**: Use synthetic examples only. Raw answer strings, preview text, recorded audio, and live transcripts are not written to SQLite. Browser notes and nicknames stay in `localStorage` under a profile-scoped key; clear site data before sharing a device. Deleting a profile removes its SQLite records via cascading foreign keys (without secure disk erasure).
- **Adult role boundary**: Adult / Teacher mode is self-confirmed in-browser with no separate adult account or identity check beyond optional owner-only Tailscale Serve headers. Do not store target child profiles or personal identifiers.
- **Rate limits & timeouts**: Live speech (`/listen`, `/voice` `speak`, `/live/start`) shares a SQLite `speech_budget` cap of `4/minute` and `12/24 hours`. Live relay allows `1` active stream per session, `2` global streams, `30 s` max duration, and `8 s` idle timeout with zero auto-reconnects.
- **Testing limitations**: Unit and browser checks use synthetic data and fake media devices; no real human or child voice recordings were captured, and no real learner efficacy trial or full screen-reader audit has been run.

---

## Verification & Test Suite

Run the full **47-test** unit & independent mathematical verification suite (no external network calls):

```bash
.venv/bin/python -m unittest discover -v
```

Latest verified result on this v2 candidate: `Ran 47 tests in 3.711s — OK`.

| Test file | Tests | Coverage |
| :--- | :---: | :--- |
| [../test_class12.py](../test_class12.py) | 8 | All 13 Class 12 chapters, 6 unit weights = 80+20, unique IDs, official links, **independent math checks for all 78 items**, deterministic grading (`fraction`/`choice`/`tuple`/`matrix2`), cross-grade isolation, unseen 24h review, structured adult plan persistence, Call Pip routing & excluded-topic rejection |
| [../test_memory.py](../test_memory.py) | 11 | Grading, retry separation, 24h clock, consent/isolation, CSRF/HTTP boundaries, delete, stale tokens |
| [../test_trail.py](../test_trail.py) | 7 | Both 5-step Class 10 topics, choices, clue gating, coach opt-in, legacy prompts, concurrency guards |
| [../test_voice.py](../test_voice.py) | 8 | Study router, adult planning, WAV validation, consent, `speech_budget`, HTTPS cookie boundary, `bulbul:v4-flash` / `ritu_en_edtech` params |
| [../test_realtime.py](../test_realtime.py) | 9 | Realtime relay URL sanitization, sequence ordering, queue overflow, partial→final, rate budget, Call Pip guardian consent, no key leak/retry |
| [../test_ui_contract.py](../test_ui_contract.py) | 4 | Bootstrap splash & retry, clean student home / Me→Adult mode boundary, skeleton `aria-busy`/cancel/retry/reduced-motion, no secrets/private hostnames |

Additional checks:

```bash
python3 benchmark.py   # Compares memory-off, whole-log, and versioned preference context
python3 ops/smoke.py   # Synthetic end-to-end check against your configured Tailscale HTTP preview
```

---

## Shipped vs Planned

| Area | Status | Notes |
| :--- | :---: | :--- |
| Class XII Maths (041) 13 chapters / 78 checks | Shipped | Sample deterministic checks across 6 CBSE units (not full mastery) |
| Class X Probability & Grouped mean 5-step trails | Shipped | Exact rational grading, clues, separate retries, 24h server-clock gate |
| Call Pip full-viewport voice mode + live captions | Shipped | Turn-based voice, `AnalyserNode` envelope, consented `saaras:v4` partials & review |
| Clean student home + Me → Adult / Teacher mode | Shipped | Read-only home banner only when confirmed; self-confirmed adult planning |
| Live dictation & Call Pip partials (`saaras:v4`) | Shipped | Live HTTPS/localhost only via `realtime.py` + `websockets==17.4` (`adult-send` & `guardian-send`) |
| Ritu tutor voice (`bulbul:v4-flash`) & offline clips | Shipped | `ritu_en_edtech`, 7 Class X `clips/*.ogg`; Class XII captions/links only |
| Bootstrap splash & skeleton loading states | Shipped | Init-only splash, `120 ms` delayed skeletons, Cancel/Retry, reduced motion |
| Multi-user student/teacher accounts & login | Planned | Not included; local single-profile/owner-only prototype |
| Complete mastery objectives & Class XII audio clips | Planned | Currently partial sample objectives; Class XII has captions/links only |
| On-device / offline STT models | Planned | Not included; live STT uses optional Sarvam API |

---

## Related Documentation

- [../DESIGN.md](../DESIGN.md) — Approved palette, typography, accessibility, and integration decisions
- [../MOTION.md](../MOTION.md) — Web Animations API timings, Pip character states, and reduced-motion rules
- [../VOICE.md](../VOICE.md) — Call Pip, live dictation relay, Ritu TTS parameters, and privacy controls
- [EVAL.md](EVAL.md) — Deterministic evaluation gates and recorded verification observations
- [V2_PLAN.md](V2_PLAN.md) — Frozen contracts and Pip’s Trail design decisions
- [AGENT_TASKS.md](AGENT_TASKS.md) — Historical task breakdown for the v2 prototype
