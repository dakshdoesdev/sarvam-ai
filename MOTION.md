# Motion guide
Pip’s Trail uses the Web Animations API and CSS. No framework, sound,
timing-dependent scoring, loading animation gate or remote code.
The interface redraws synchronously, then decorates the resulting view.
Replacing a view removes its animations. Epochs invalidate late feedback.

| Moment | Direction and duration |
| --- | --- |
| Open and return | 360 ms directional zoom with opposing offsets, one lesson anchor and cubic-bezier(.18,.92,.3,1.1) |
| Next puzzle | 48 px from right over 250 ms |
| Trail steps | 260 ms entrance, 35 ms stagger |
| Navigation | Responsive pill moves one tab width in 350 ms |
| Press and choice | 90 ms compression, 250–290 ms spring lift and tick |
| Hint and correction | 320 ms drawer with focus, or gentle 5 px nudge |
| Progress | 380 ms scale from prior submitted count |
| Pip | Two blinks, one wave, thinking tilt, 520 ms hop with scarf 50 ms behind, brief wing flap |
| Completion | One hop and smiling eyes on the completed map |

The eased spring uses cubic-bezier(.19,1.42,.38,1). Reduced motion skips
WAAPI and CSS transitions, retaining the selected tick, static indicator,
feedback and visible progress. The wheel is deterministic, with equal
wedges. The highlighted event is independent of the submitted answer.
No simulated random spin or autoplay audio.

Design references reviewed for interaction patterns
[shared view](https://motion.dev/examples/js-shared-view-animation),
[spring](https://motion.dev/examples/js-spring),
[press](https://motion.dev/examples/js-press),
[MDN transitions](https://developer.mozilla.org/en-US/docs/Web/API/View_Transition_API/Using),
[character performance](https://blog.duolingo.com/world-character-visemes/)
and [state machines](https://rive.app/docs/editor/state-machine/state-machine).
The app implements its own CSS/SVG states without borrowing artwork.
