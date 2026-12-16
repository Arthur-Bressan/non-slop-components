# Modal keyboard check

Use this gate for modal dialogs and modal sheets only, including when the
same component changes layout at a breakpoint. Use the project's existing
modal primitive when possible; a new dependency is not required.

## Run before calling the UI ready

1. At the mobile and desktop layouts (e.g. 390×844 and 1280×800), open the
   modal using its trigger and verify the actual focus target is inside.
2. Walk all tabbable controls in both directions. Check the active element
   after **every** physical or browser-driven key press. From the last
   tabbable control, Tab must land on the first. From the first,
   Shift+Tab must land on the last. A one-control modal stays on that
   control in both directions. If focus lands on `body`, browser chrome,
   or another element outside the modal even once, fail the run.
3. Start again for each supported dismissal (Esc, close button, backdrop,
   gesture, etc.). Verify the modal closed and focus returned to the
   trigger, or to a logical target if the trigger disappeared. Confirm
   the background cannot be operated while the modal is open.
4. Record pass/fail/untested per check and viewport. Don't report pass
   from code inspection, a screenshot, or an automated accessibility
   scan alone. If a boundary fails, fix the primitive or its keyboard
   behavior and rerun, without trapping focus in non-modal overlays.

### Optional Playwright assertions

After verifying entry and walking the controls, pass the modal locator
and the **actual** first and last tabbable controls for this state. Reuse
the project's browser runner; manual key presses with the same observations
are also valid. These assertions cover wraparound only, not dismissal.

```js
for (const [from, key, to] of [
  [last, 'Tab', first],
  [first, 'Shift+Tab', last],
]) {
  await from.focus();
  await expect(from).toBeFocused();
  await page.keyboard.press(key);
  const observed = await modal.evaluate((node) => {
    const active = node.getRootNode().activeElement;
    return {
      inside: Boolean(active && node.contains(active)),
      target: active?.id || active?.tagName || '(no focused element)',
    };
  });
  expect(observed.inside, `${key} moved focus to ${observed.target}`).toBe(true);
  await expect(to).toBeFocused();
}
```

The immediate containment assertion catches a one-keystroke escape. A
sequence that leaves the modal and then re-enters is **not** a pass.
