# Before/after

Both sides show the same pages with the same data, users, viewport, typed input and marks. Only the code differs.

## One steps file, two runs

Write the pages as `pair(...)` calls and run the same `steps.js` twice: `capture.py … --side before` against the old code, then `--side after` against the new. The before run skips every `shot`. A step only the new version has goes inside `if (SIDE === 'after') { … }`.

- **Marks** must match both versions: find an element by its label (`/^Total:/`), role or structure, never by the value that changed. Notes name the thing (`total`); the values go in the pair's caption
- **Data**: create the records at the start of each run and remove them at the end, so both sides start equal. Type the same input on both: `8.5` shows what each version does with it

## Get the old code running

- **Nothing the app runs is edited yet**: run the before side now, against the running app. This is the cheap moment, so take it ahead of the first edit to the app
  - Called for this side only, as `/story` does right after branching: look at the images, keep `capture/steps.js` and return to the caller. The after run reuses that file, adds the `shot` calls, and does the pairs, table and hand-over
- **Already edited**: the old code needs a folder and a server of its own, and that server starts only after the user's yes. A request for before/after, however clear, isn't that yes: they may not expect a second copy of their app on the same backend. If their message already allows the server itself, start at 3
  1. Finish and clean up everything that needs only the new code: the other images, the after side, `index.html` and `evidence.md` if there is one
  2. End your report with the question, naming the port, and stop there: `May I run the old code on port 8942 for the before side?`
  3. With the yes, give the old code its folder and leave the user's checkout, uncommitted work and servers alone:

     ```bash
     git merge-base HEAD <base>
     git worktree add --detach <folder outside the repo> <that commit>
     ```

  4. Point its frontend at the same backend and test data, and run the before side with that port in `--base-url`. Stop it, run `git worktree remove` on the folder, make the pairs, then bring `index.html` and any `evidence.md` up to date
- **The API or schema changed too**: the old frontend now talks to the new backend, so its picture may not be what users really had. Say so in the pair's caption, or leave the page without a before side and say why. Migrations and data stay where they are

## Make the pairs

`captions.json` maps each name to the change in values, or `no change` for a page that shows nothing broke: `{"01-list": "Total 4,450.50 → 3,600.00"}`.

```bash
python3 <skill-dir>/scripts/compare.py .story/<slug>/screenshots --session teacher --captions .story/<slug>/capture/captions.json
```

This renders `screenshots/compare/<name>.png`, before on the left, from the images each side's latest run captured. A name on one side only is a page that was added or removed: say which. Run it again whenever a side is captured again; the gallery marks a pair older than its images `Out of date`. With an `evidence.md`, add a `## Before / after` list to it: name, page, change.

## Without a screen

Send the same request, call or command to both versions and put the outputs side by side in `screenshots/compare.md`, as a two-column table or a `diff` block: status and trimmed body for an API (`POST score 7.25: 201 saved → 400 refused`), input → output for a calculation, schema diff and row counts for a migration, timings over the same data and run count for performance. A refactor shows identical output. Strip tokens, passwords and personal data.
