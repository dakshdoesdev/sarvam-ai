# Recall • Class 10 Maths
P0. A synthetic learner completes three first attempts per topic. Keep evidence
separate from optional coaching preferences. Tutor offers worked feedback,
a hint and retry. Practice uses the approved style and a fresh question.
A different unhinted check unlocks after 24 hours. No inferred mastery.
P1. Show sources, history, undo, revoke, and complete profile deletion.

## Frozen contracts
Lesson = topic (probability | mean), title, source, items.
Item = id, prompt, hint, answer (exact Fraction), distractors (rational → possible
pattern), work. Answers and work stay server-side until submission.
Attempt = topic, item, phase, correct, signal or null, hinted, time. Store
first attempts independently of retries. Never store the response string.
Proposal = topic, style (guided | concise), evidence (latest attempt ID),
version, token, source. Only topic and style come from classification. Reject
extra fields. Bind one-use token to cookie session and topic for five minutes.
Confirm creates an event. Undo appends the preceding state, revoke appends
empty style, delete removes both topics and outstanding previews.

## Decisions
Use original problems on classical probability, complements and grouped mean.
No binomial distribution, textbook copying, affiliation, or student accounts.
[CBSE Class X Unit VII](https://cbseacademic.nic.in/web_material/CurriculumMain27/SecPart1/Maths_SecP1X_2026-27.pdf#page=7)
and [NCERT Maths](https://ncert.nic.in/textbook.php?jemh1=10-14)
guide scope. No LLM grading. One local server, SQLite, no public release.

## Pip’s Trail revision
Decision — keep the prior baseline as rollback and retain the two isolated services.
SQLite adds trail metadata by attempt ID with cascading deletion. Pre-trail
rows use their original prompt and are marked earlier version. The same
item numbers keep original exact answer keys. New context versions use a
marble draw and cards, or bus waits and leaf lengths.
First submission unlocks feedback and counts once. After a wrong diagnostic
the UI offers up to two clues, one retry or an explicit worked solution.
A retry never replaces the first result. The two remaining checks have no
clue endpoint. The last is unavailable until 86400 seconds after transfer.
The topic map gives only titles for future checks. No mastery inference.
The server enforces sequential submissions. Feedback after the third
diagnostic is the recap, and the fourth question is independent practice.
An optional live second clue uses an exact two-ID selector. Only authored
clues leave the app. No provider text renders as advice or becomes a grade.
