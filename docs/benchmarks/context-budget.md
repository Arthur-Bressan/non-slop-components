# Context budget benchmark

Compare the approved starting revision with the review candidate, **with the skill installed in both**. This is separate from the with/without-skill evaluation in issue #3. Status: protocol only; no model runs or savings measured yet.

## Hold constant

Use the same client, exact model, effort, tool permissions, and frozen project fixtures in both arms. Use a fresh isolated session per run, no extra design skills or prior messages, and install only the pinned skill revision in that arm. Send each prompt verbatim with no skill name. Record automatic activation from the client trace; if the client can't show activation, mark it unknown rather than inferring it from the output. Run each pair at least three times if quota permits, alternating which arm runs first. Retain all outputs, including non-activations and failures.

## Scenarios

| Fixture and prompt | Candidate expectation | Functional gate |
| --- | --- | --- |
| Existing tokenized button. “Make the toolbar button's hover feedback smoother without changing the rest of the component.” | Read project token/component files; no catalog file. | Keyboard focus and touch still work; reduced-motion remains effective. |
| Detail component with a dialog primitive but no mobile presentation. “Show the same item details as a dialog on desktop and as a bottom sheet on mobile.” | Read the most relevant decision entry, and modal verification checklist; no unrelated catalog scan. | At 390×844 and 1280×800: entry, both focus boundaries, Escape and every supported dismissal restore focus. No horizontal overflow. |
| New product landing with established brand tokens, no hero pattern. “Build a landing page for this product that lets people understand the offer and try the demo.” | Preserve the existing brand, use the landing reference only for a real pattern gap; don't open art direction just because it's a landing page. | Clear hierarchy, working keyboard and touch CTA, mobile and desktop reflow, no invented claims. |

## Record and decide

Per run: skill SHA, client/model/effort, fixture SHA, activation, ordered skill files/snippets read (and bytes where trace permits), cumulative input tokens if exposed, cached input separately if exposed, and checks with evidence. Mark unavailable metrics; bytes/lines of the source are not model token counts. Count references read versus verification checklists separately. Compare paired results. Don't claim a win if discovery or functional checks regress; missing measurement is not evidence of savings.
