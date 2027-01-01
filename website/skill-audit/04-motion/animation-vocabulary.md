# Animation vocabulary — SLAY website motion audit

**Skill:** [animation-vocabulary (pinned source)](https://github.com/ThunderKhan/dua-studio/blob/c2fc3c756c7ecfb97a51db1412050cfadb475b69/.agents/skills/04-motion/animation-vocabulary/SKILL.md), complete file, blob `e976138ced9ba6e9ecc3d65236c9ec24b753d9c0`. The directory has no additional reference file beyond upstream provenance. This is specifically a reverse-lookup *naming* glossary, not a mandate to design or add effects.

**Checkpoint:** `0455379fb1350817963a4bb5c2e242ba2ff885d2`; all 12 actual website app/component source files plus `design.md` byte-matched their Git blob hashes before serving the immutable production export. Reviewed CSS, JSX, reduced-motion behavior, and browser computed properties with local Chromium. No network calls to third-party services.

## Actual effect vocabulary and intent

| Original area | Precise vocabulary | Verified implementation and purpose |
| --- | --- | --- |
| Setup grid | Scroll reveal + fade in + translate | IntersectionObserver marks individual cards once, progressively revealing children via opacity and 16px vertical movement over 700ms ease-out. Static readable content precedes observer attachment; this is viewport entrance, not scroll-driven animation or stagger. |
| Decorative wings | Idle animation / loop; mask | The 28s linear repeating mask-position shimmer is decorative, not skeleton/shimmer loading, a scanner, a progress indicator, or product output. Hidden below 640px; the reduced-motion version is static. Its necessity is a separate purposeful-motion decision, not a reason to redesign under this vocabulary skill. |
| Copy install command | Confirmation scale keyframe (closest to press/tap feedback) | Only a successful clipboard operation triggers the 300ms ease-out keyframe, reaching scale .975 at 35%, and a 1800ms visible/announced confirmation. This is not a spring, bounce, loading animation, or fake copied state. Feedback remains meaningful without the scale animation. |
| Benchmark report selector | Layout animation / interpolation | Existing proportional bars tween `flex-grow` over 300ms ease-out. They communicate the change between measured strata; numeric values, selected run and report link switch to the actual record, not a number ticker or a new benchmark. Row values already use tabular numbers. The data bars are not measured animation-performance claims. |
| Follow progress / See measured results | Hover effect + translate | A 200ms arrow translation, 2px and 3px respectively, provides a small link affordance without moving the containing button. Reduced motion removes interpolation, not the immediate state cue. |
| OS and output selectors; View full command; mobile menu | State change / disclosure, not animated transitions | They update immediately. Menu is an ordinary disclosure with Escape/focus return, not a popover animation, origin-aware animation or accordion transition; expanding the full command switches wrapping without animating layout. No need to add movement to frequently used controls. |

## Actual verification

Chromium at 390px and 1440px in normal and `prefers-reduced-motion: reduce` modes:

- Before/after reveal opacity is 0 → 1 with translate 0 16px in normal motion and 1 → 1 with no translate in reduced motion; after the observer, normal computed durations are 0.7s for opacity and translate, reduced is `transition: none`.
- At 1440px the current-to-prior benchmark SLAY bar progresses 7.484 → 11.063 → 12.297px (computed intermediate frame, 300ms flex-grow tween). In reduced motion it switches directly 7.484 → 12.297px with no transition. At 390px the endpoints are 3.688 → 6.063px. Both modes display prior f31fe51, 4.51ms, the specific AMD host and pinned integrated study link. No timing or performance figure altered. 
- Report arrow ends at translate 3px; normal computed duration 0.2s and reduced `transition: none` (instantaneous state change). 
- The actual install clipboard matched the displayed command; `data-copied` was true only for success, reset afterwards; computed keyframe was `copied` / .3s normal, `none` reduced. The mobile normal copy control briefly scaled (44→42.97px), recovered to 44; reduced stayed 44. Timing of browser event observations is not itself a benchmark; a first desktop probe used a fixed 45ms wait which missed the success state under shared load, so the desktop rerun waited for the actual state instead and passed.
- Selecting Windows in one real installer updated both OS tab groups immediately, with no animation. The mobile menu entered without animation and Escape closed it and returned focus. No page errors or failed local asset requests in the passing cases.

**Disposition:** vocabulary recorded and actual behavior verified; no source edit. The existing canonical design guide already records the key timings and reduced-motion rule. This naming-specific skill does not justify a generic animation pass, arbitrary entrance effect, new dependency, benchmark change, or a change to the approved SLAY terminal design. A separate purposeful-motion audit may assess whether the ambient idle loop should exist; this ledger is descriptive, not blanket accessibility or performance certification.
