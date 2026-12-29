# Call Pip, Voice Study Chat & Adult Planning (`VOICE.md`)

Public technical reference for the **Call Pip** full-viewport voice companion, the **Study with Pip** card chat, and the separate **Adult / Teacher** planning flow in **Recall v2** (original submitted hackathon v1 release is preserved under tag `hackathon-demo-v1`).

## Live vs Offline Mock & Operator Preview Setup

Recall runs offline by default without an API key and fails closed instead of silently switching between live and mock modes. Optional operator-configured private previews use generic placeholders below — replace `device-host.tailnet-name.ts.net` with your own Tailscale MagicDNS hostname and never expose loopback backends publicly or enable Funnel.

| Surface | Example URL | Mode | Microphone / Live Sarvam | Auth & Security |
| :--- | :--- | :--- | :--- | :--- |
| Local laptop | `http://127.0.0.1:8766` | Offline mock or live (`recall-local.service`) | Enabled on localhost (`isSecureContext === true`) only when `SARVAM_API_KEY` is set and consent is given | Exact `Host: 127.0.0.1:8766`, `Origin`, `X-Recall: v2` |
| Private Tailscale HTTP (fallback) | `http://device-host.tailnet-name.ts.net:8766` | Offline mock (`recall-phone.service`, `127.0.0.1:18766`, `SARVAM_API_KEY` unset) | Disabled (`isSecureContext === false`, mock mode); typed requests & Class X `.ogg` clips work | Tailnet-only Serve, owner login header check, exact `Host`, `Origin`, `X-Recall: v2` |
| Private Tailscale HTTPS | `https://device-host.tailnet-name.ts.net` | Optional live (`recall-https.service`, `127.0.0.1:18768`, `RECALL_HTTPS=1`) | Enabled over secure context when `SARVAM_API_KEY` is set and explicit consent is given | `__Host-recallvoice` `Secure; HttpOnly; SameSite=Strict` cookie + owner login header check, tailnet-only Serve (no Funnel) |

### Operator Notes for Private Tailscale Serve

- Route `https://device-host.tailnet-name.ts.net/` (tailnet-only, no Funnel) to `http://127.0.0.1:18768` (`recall-https.service`), and optionally route HTTP port `8766` to `http://127.0.0.1:18766` (`recall-phone.service`) as a mock-only fallback.
- `phone.py` discovers the Tailscale owner login and MagicDNS hostname dynamically at startup via `tailscale status --json`; restart the service if the account or machine name changes.
- Keep unit templates under [ops/](ops/) generic and store `SARVAM_API_KEY` only in an external operator-managed environment file (never in the repository). No production public host is provided.

## Features & UX

- **Call Pip full-viewport voice mode** (`index.html`, `voice.css`, `voice.js`, `trail.js`):
  - **Entry screen**: warm cream/mint backdrop, original layered SVG Pip inside a circular scalloped ring, honest capability check status (no fake network delay), course/chapter pills with real progress, caption toggle, `Start call`, and coral-red `End call` button.
  - **Active call scene**: original layered closeup Pip SVG against a cream/teal snowy hill and evergreen backdrop (subtle pointer parallax on fine pointers only, disabled under `prefers-reduced-motion: reduce`).
  - **Distinct moods**: `idle`, `listening`, `think`, `speaking` (articulated beak/mouth driven by the real Web Audio `AnalyserNode` volume envelope only while audio actually plays), `puzzled`/`encourage`, and `cheer`.
  - **Controls & safe-area dock**: back/escape button, topic + real completed attempt pill, Settings gear sheet, and fixed bottom dock (`Replay`, `Mute`/`Sound`, central `Speak`/`Stop`/`Type`, `CC` caption toggle, `End`). On mic denial, insecure context, or offline mock mode, the center action falls back cleanly to `Type` without faking recording.
  - **Honest turn-based lifecycle**: never auto-listens, auto-streams, auto-uploads, or autoplays audio on navigation. Includes toggleable caption overlay, in-memory transcript sheet, typing fallback, and editable transcript review before submission.
- **Classic Study chat & Adult / Teacher planning**:
  - `Study with Pip` card view (`data-do="study"`) supports typed/voice queries across supported Class X topics (`probability`, `mean`) and Class XII chapters (`c12-ch01`..`c12-ch13`).
  - `Me & Settings → Adult / Teacher mode` (`data-do="adult"`) keeps the student home clean and provides preview, edit-invalidation, one-use token confirmation, undo, and reset without altering learner scores, progress, notes, or attempts. A read-only **Today’s assigned plan** banner appears on home only when confirmed for the active course.
  - Excluded old-syllabus CBSE topics are omitted from exercises and rejected in routing.

## Live Speech (`saaras:v4`) & Consent Separation

Live transcription runs through the bounded, session-scoped server relay in `realtime.py` (`/live/start`, `/live/append`, `/live/poll`, `/live/stop`) using `wss://api.sarvam.ai/speech-to-text-realtime/ws` and pinned `websockets==17.4` (BSD-3-Clause, see [requirements-live.txt](requirements-live.txt)). It is available on live HTTPS (`RECALL_HTTPS=1`) or localhost with `SARVAM_API_KEY` set; HTTP phone preview remains mock-only.

- **Adult Plan dictation (`intent` omitted / `adult_plan`)**:
  - Requires `role: "adult"`, `consent: true`, and header `X-Voice-Consent: adult-send`.
  - Explicit consent card appears before opening the microphone or connecting upstream.
- **Call Pip live partial captions (`intent: "call_pip"`)**:
  - **Adult role**: requires `role: "adult"`, `consent: true`, and `X-Voice-Consent: adult-send`.
  - **Student role (guardian-authorized)**: requires `role: "student"`, `consent: true`, `guardian_present: true`, and `X-Voice-Consent: guardian-send`.
  - Batch `/listen` fallback (`audio/wav`, 16 kHz mono 16-bit PCM) enforces the same consent separation, plus `X-Guardian-Present: true` for `guardian-send`.
- **Streaming behavior**:
  - Sends raw 16 kHz mono 16-bit PCM (`linear16`) chunks in ~100 ms (`3200`-byte) frames with client resampling validation and strictly sequential `X-Seq` (server allows up to `16000` bytes per chunk).
  - Supported languages: `en-IN` and `hi-IN`.
  - Server holds `API-SUBSCRIPTION-KEY` exclusively in the upstream header (never exposed to browser or WebSocket subprotocol).
  - Surfaces live `transcript.partial` updates visually separated from **Finalized** text inside an editable review control; `Stop` flushes remaining audio and replaces partials with `transcript.final` (no duplicate accumulation); `Cancel` wipes in-memory state and invalidates late responses. Plans and answers are never applied or graded automatically.

## Voice Synthesis (`bulbul:v4-flash` / Ritu v4) & Class XII Scope

- **Model & voice parameters** (`voice.py`): `model: "bulbul:v4-flash"`, `speaker: "ritu_en_edtech"`, `language_code: "en-IN"`, `output_audio_codec: "wav"`, `speech_sample_rate: 24000`, `pace: 0.97`.
- **Pre-authored Class X clips (`clips/*.ogg`)**: 7 offline Opus 48 kHz mono clips (`probability`, `mean`, `complement`, `retry`, `cheer`, `count`, `weight`) generated from the exact English strings in `voice.LINES`, enabling offline replay and mock fallback without API calls.
- **Class XII chapters (`has_clip: false`)**: Class XII chapters return captions and official NCERT/CBSE lesson links only — **no pre-authored Class XII audio clips are bundled**.

## Privacy, Security & Resource Limits

- **No raw audio or transcript persistence**: recorded WAV buffers, PCM chunks, and live/in-memory transcripts stay in memory only and clear on cancel, discard, call end, navigation, `visibilitychange`, `pagehide`, or profile deletion. Raw answers, preview text, recorded audio, and transcripts are not written to SQLite.
- **No overlapping mic & speaker**: starting capture stops playback; active capture or pending review blocks clip/TTS playback.
- **Strict request & cookie boundaries** (`server.py`, `phone.py`, `realtime.py`):
  - Exact single `Host`, `Origin`, `Tailscale-User-Login` (when owner-bound), and `X-Recall: v2` checks via `get_all`.
  - `recall2` cookie on HTTP and `__Host-recallvoice` `Secure; HttpOnly; SameSite=Strict` cookie on HTTPS proxy (30-day `Max-Age`).
  - No silent live-to-mock fallback; no API keys in client payloads, SQLite, or logs.
- **Rate limits & timeouts**:
  - Shared SQLite `speech_budget` cap across `/listen`, `/voice` (`speak`), and `/live/start`: `4/minute` and `12/24 hours`.
  - Realtime relay caps: `1` active stream per session, `2` global streams (`MAX_GLOBAL_STREAMS = 2`), `30 s` max duration (`MAX_DURATION_S = 30.0`), `8 s` idle timeout (`MAX_IDLE_S = 8.0`), `25` queued outbound frames (`MAX_QUEUE_FRAMES = 25`), `6 s` connect timeout, `4 s` flush timeout, zero auto-reconnects.
  - HTTP timeouts: `16 s` upstream provider timeout, `21 s` client abort on batch `/listen`, `10 s` server request body timeout.

## Verification

Run the offline **47-test** unit and contract suite (zero external network calls or API keys required):

```bash
.venv/bin/python -B -m unittest discover -v
```

Test coverage across all 6 suites (`Ran 47 tests in 3.711s — OK` on this public candidate):

- `test_class12.py` (8): 13 Class XII chapters, 6 CBSE unit weights, independent math verification for all 78 items, deterministic grading, cross-grade isolation, unseen 24h review, structured adult plan persistence, Call Pip routing & excluded-topic rejection.
- `test_memory.py` (11): grading, retry separation, 24h server clock, consent/isolation, CSRF/HTTP boundaries, delete, stale tokens.
- `test_trail.py` (7): Class X 5-step topics, choices, clue gating, coach opt-in, legacy prompts, concurrency guards.
- `test_voice.py` (8): study router, adult planning, WAV validation, consent, `speech_budget`, HTTPS cookie boundary, `bulbul:v4-flash` / `ritu_en_edtech` parameters.
- `test_realtime.py` (9): relay URL sanitization, sequence ordering, queue overflow, partial→final transition, rate budget, Call Pip `adult-send` & `guardian-send` consent separation, HTTPS & `/listen` guardian header enforcement, no key leak or retry.
- `test_ui_contract.py` (4): bootstrap splash & retry, clean student home / Me → Adult mode boundary, skeleton `aria-busy`/cancel/retry/reduced-motion, no private hostnames or secrets in frontend assets.

## Limitations

- **No human or child voice testing**: automated verification uses synthetic data, mocked provider/relay runners, and fake media devices — no real human or child voice recordings were captured or evaluated, and no real learner efficacy trial has been run.
- **No production auth or public host**: Adult / Teacher mode and guardian presence are self-confirmed in-browser with no separate authenticated adult/student accounts beyond optional owner-only Tailscale Serve headers.
- **Class XII audio**: Class XII chapters currently provide captions and official lesson links only (`has_clip: false`).
- **Live dictation dependency**: realtime `saaras:v4` streaming requires pinned `websockets==17.4` from [requirements-live.txt](requirements-live.txt); standard library Python alone supports offline mock mode and batch endpoints.
- **Language scope**: pre-authored voice lines (`voice.LINES`) and Ritu TTS remain `en-IN` English; realtime/batch STT accepts `en-IN` and `hi-IN`.
- **Accessibility & device scope**: no full screen-reader audit or physical handset latency test is included in this repository.
