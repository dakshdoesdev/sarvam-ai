# Recall design swarm — paste this into Codex

Work from feature/ncert-trail in a new integration branch. Read AGENTS.md and inspect Recall.html and trail.py first. This sprint prioritizes Class 10 Probability. Keep the original approval demo available. Run up to three independent workers in separate worktrees, then integrate after review. If subagents are unavailable, run the roles sequentially and report that.

## Design lead
Inspect https://dribbble.com/shots/26186785-Kids-Learning-App-UI-Gamification-Design-System-For-Kids and https://www.pinterest.com/search/pins/?q=gamified%20learning%20path%20app%20ui and https://blog.duolingo.com/how-streaks-keep-duolingo-learners-committed-to-their-language-goals/ . Record which references actually opened. Study hierarchy, progress, hints and return cues. Produce two original mobile layouts with Pip, our scarf-wearing penguin. Keep the cream, ink, mint and mango palette. No copied screens, characters, assets or wording. Compare at 360px and 1280px. Pick the clearest next step. Own Recall.html only. Keep one primary action and one question per screen. Illustrate outcomes after an attempt. Add keyboard focus, touch targets, screen reader feedback and reduced motion. Keep reminders optional, dismissible and free of guilt. Test a long nickname, empty notes, provider failure and a completed trail.

## Learning engineer
Own lessons and tests in new files. Use https://github.com/Nar101/learn-anything/blob/main/SKILL.md as the pedagogical reference. Check the NCERT source per concept. Give an original example, ask for retrieval, offer a hint, then change the context. Freeze answers before showing questions. Store first-attempt results separately from retries and assisted attempts. Use a fresh unseen review after 24 hours. Keep learner notes unchanged. Never infer mastery from visits. Propose an interface before editing shared files.

## Sarvam and privacy engineer
Own trail.py and its tests. Work on opt-in, topic-only personalization through the existing preview and confirmation API. No automatic writes. Send only approved minimal context. Test timeout, invalid provider data and missing key. Keep local grading authoritative. Review hints for answer leakage. Build a clear local-data reset and avoid shared-device exposure.

## Coordinator and review
Freeze the data contract before delegation. Integrate UI and content together. Run Python tests and browser journeys for each puzzle, stale requests, reload, reminders and notes. Capture desktop/mobile screenshots and report actual failures. Update the image-first README with verified features. No deployment or submission.