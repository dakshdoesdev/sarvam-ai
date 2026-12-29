<div align="center">

# Recall

### Learn today. Remember tomorrow.

**Meet Pip, an AI maths companion that learns how to teach you.**

A playful, voice-first learning experience for NCERT mathematics, powered by Sarvam AI.

**Class X & XII · Interactive practice · Voice tutoring · Personalised review**

**[▶ Watch the final 1:04 product demo](https://github.com/dakshdoesdev/sarvam-ai/releases/tag/recall-v3-demo)** · [Mobile download](https://github.com/dakshdoesdev/sarvam-ai/releases/download/recall-v3-demo/Recall-V3-Original-Voice-Mobile.mp4) · [Run locally](#try-recall)

<a href="https://github.com/dakshdoesdev/sarvam-ai/releases/tag/recall-v3-demo"><img src="docs/screenshots/hero-home-1280.png" alt="Recall's interactive Class XII home and maths exercise — open the product demo" width="100%"></a>

</div>

## Meet Pip

Most AI tutors give you an answer and move on. Recall helps students work out the answer themselves, remembers which explanations help, and brings the concept back for practice.

<div align="center">
<table>
<tr>
<td align="center"><img src="docs/screenshots/home-390.png" alt="Personalised learning trail" width="210"><br><b>Your learning trail</b></td>
<td align="center"><img src="docs/screenshots/class12-matrices-390.png" alt="Interactive matrices exercise" width="210"><br><b>Learn by doing</b></td>
<td align="center"><img src="docs/screenshots/call-entry-390.png" alt="Start a conversation with Pip" width="210"><br><b>Talk to Pip</b></td>
</tr>
</table>
</div>

| **13** Class XII chapters | **78** original practice checks | **2** Class X topics | **47** automated tests |
| :---: | :---: | :---: | :---: |

## Early classroom feedback

I tried Recall with children at a school, and they loved using the app. This is firsthand, informal feedback, not a formal study of learning outcomes.

## The learning loop

**Choose a topic → Try it → Get a hint → Solve independently → Review tomorrow**

- **Guided practice:** visual maths, progressive hints and independently graded retries. The answer checker is deterministic, not an LLM guessing whether you're right.
- **Call Pip:** a full-screen voice companion with animated expressions, live captions, editable transcripts and spoken Class X explanations.
- **Parent & teacher mode:** dictate a custom study plan, preview it, and confirm it before it appears on a student's trail.
- **Memory with control:** see, change or undo saved learning preferences. A new review question unlocks after 24 hours.

<div align="center">
<img src="docs/screenshots/call-active-1280.png" alt="Pip's active conversation interface" width="92%">

<img src="docs/screenshots/recall-tour.gif" alt="Animated walkthrough of the learning experience" width="72%">
</div>

## Built with Sarvam AI

| Model | Role in Recall |
| :--- | :--- |
| **Sarvam 105B Conversations** | Extracts learning preferences and selects optional authored guidance. |
| **Saaras v4** | Turns student and teacher speech into live, editable captions. |
| **Bulbul v4 Flash** | Gives Pip a natural Indian English voice using Ritu. |

Sarvam runs server-side with explicit consent. The app can also run in offline mock mode without an API key.

## Try Recall

Clone the repository and start the local prototype with Python 3.10+:

```bash
git clone https://github.com/dakshdoesdev/sarvam-ai.git
cd sarvam-ai
python3 server.py
```

Open **http://127.0.0.1:8766/**.

To enable the optional live Sarvam integration, see [setup and architecture](docs/PROJECT_DETAILS.md) and [requirements-live.txt](requirements-live.txt).

```bash
python3 -m unittest discover -v
```

## Under the hood

Browser UI · Python · SQLite · Web Audio · Sarvam API

[Technical architecture, test evidence, screenshots and full syllabus mapping →](docs/PROJECT_DETAILS.md)

<details>
<summary>Prototype scope, privacy and credits</summary>

Recall includes sample practice aligned with all 13 Class XII Mathematics (041) chapters (six original checks per chapter) and two Class X topics. It is not full syllabus mastery. Class XII Call Pip currently returns captions and lesson links; spoken clips cover Class X. Live-caption demo footage uses a synthetic microphone fixture. No production multi-user authentication or learning efficacy study is claimed. This prototype is intended for loopback or an owner-only private network.

Raw recorded audio and live transcripts are not persisted to SQLite; browser notes remain local. Live speech requires explicit consent. See [project details](docs/PROJECT_DETAILS.md) for limits, data handling and testing.

Curriculum references: [CBSE Class XII Mathematics](https://cbseacademic.nic.in/web_material/CurriculumMain27/SecPart2/Maths_SecP2_2026-27.pdf#page=7), [NCERT Part I](https://ncert.nic.in/textbook.php?lemh1=1-6), [NCERT Part II](https://ncert.nic.in/textbook.php?lemh2=7-7), [CBSE Class X Mathematics](https://cbseacademic.nic.in/web_material/CurriculumMain27/SecPart1/Maths_SecP1X_2026-27.pdf#page=7). Original practice items; no copied textbook pages or affiliation. Learning workflow concept adapted from [Learn Anything by Nar](https://github.com/Nar101/learn-anything), MIT. [Nunito font](https://github.com/google/fonts/tree/main/ofl/nunito), [SIL OFL 1.1](OFL.txt).

Previous [1:41 product demo](https://github.com/dakshdoesdev/sarvam-ai/releases/tag/recall-v2-demo) remains available.

Original Sarvam Year-End Hackathon submission: [pinned v1 source](https://github.com/dakshdoesdev/sarvam-ai/tree/f16db4277fcf05b0ef3a3d3b98d13a6d2721c5b8) · [original demo release](https://github.com/dakshdoesdev/sarvam-ai/releases/tag/hackathon-demo-v1).

</details>
