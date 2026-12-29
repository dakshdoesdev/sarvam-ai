# Pip’s Trail

The approved A board guided this original implementation. Cream #FCF8EF,
navy #233350, gold #F7CC52 and mint #B9DFC8 pair with a locally served
[Nunito](https://github.com/google/fonts/tree/main/ofl/nunito) variable font
under SIL OFL 1.1 (OFL.txt). Pip, dice, spinner and icons are original SVG.
No tracking pixels, external font fetches, online accounts or cloud sync.

At mobile widths the map opens one puzzle at a time. A fixed four-tab
navigation bar reserves safe-area space. Desktop shows map and lesson
side-by-side. Labels G and Y, text counts, keyboard radios, custom exact
input, focus indicators and live feedback make colour optional. A spinner
is an area diagram. Selection emphasizes the event without drawing a random
sample or deciding correctness. The Python grader decides on submission.

## Integration decisions
I reviewed an earlier internal trail prototype's design and structure
(five-step path, coin example, browser notes, nickname, optional reminder,
video reference and hint idea) to inform this implementation. The current
backend remains authoritative.
No prototype arrays, unrestricted hint response, public endpoint or branch
merge. The approved board supersedes earlier requests for multiple designs.
The concept and motion references guided the design. The prototype's
Dribbble and Pinterest searches were not used.

Only session-scoped attempts and preferences enter SQLite. Browser notes
and settings use a profile-specific localStorage key. Missing or blocked
storage leaves maths functional. Reset attempts to remove the active key
and deletes the profile via cascading references. Other devices or expired
browser profiles may retain browser-only data. Clear site data on shared devices.
No nickname or notes are fields in the network contract.

## Teaching sources
[Learn Anything by Nar](https://github.com/Nar101/learn-anything/blob/632817b900ea271bae9440096176a61c2e9d371b/SKILL.md)
is an MIT agent skill, copyright (c) 2026 Nar / 那不然. The adaptation is
conceptual. We apply frozen grading keys, one active step, evidence levels,
personal notes kept separate, changed context and later recall. There is no
runtime skill installation, generated course, AI summary or inferred mastery.
[License](https://github.com/Nar101/learn-anything/blob/main/LICENSE) and
[notice](https://github.com/Nar101/learn-anything/blob/main/NOTICE) reviewed.

[CBSE Class X Unit VII](https://cbseacademic.nic.in/web_material/CurriculumMain27/SecPart1/Maths_SecP1X_2026-27.pdf#page=7),
[Statistics](https://ncert.nic.in/textbook/pdf/jemh113.pdf) and
[Probability](https://ncert.nic.in/textbook.php?jemh1=14-14) are concept
references only. No copied textbook content or official affiliation.
The Library links to [probability](https://www.youtube.com/watch?v=7NPnxGjcBks)
and [mean](https://www.youtube.com/watch?v=WWXZFw_c6O4). YouTube oEmbed
confirmed the titles, Hindi designation and Khan Academy India Hindi channel.
The videos were not transcribed or reviewed in full. A prototype video
without a clear language label was omitted.
