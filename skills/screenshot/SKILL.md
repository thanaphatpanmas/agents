---
name: screenshot
description: >-
  Show finished work as annotated screenshots (red ring, numbered note, red caption bar): how the
  result looks, every page or state a change touched, one image per acceptance criterion, or
  before/after pairs, with an evidence table for a PR or MR. Use whenever the user asks, in any
  language, to see the result as a screenshot, for AC screenshots, before/after shots or the change
  circled ("ขอดูผลลัพธ์เป็น screenshot", "แคปแล้ววงมา", "ขอ screenshot ac", "ขอ before after"), also when
  they point at /story for the format. Not for capturing a page as it is with no change to show
  (playwright-cli), user manuals, or comparing documents.
argument-hint: "[spec | issue | list of criteria | pages] [compare | no-compare] [notes]"
---

# Screenshot

The images do three jobs: the user sees the finished result, each image shows exactly what changed and where, and once the user confirms them they go into the PR for its reviewer.

Capture and report only. Code, tests and git stay as they are, and there is no spec, security review or commit here: when the app doesn't do what it should, a picture of what it does is the finding.

**Write to the user in the language of their message**, progress notes and the final report included; when there are no words to go by, use the language of the app's screens. Captions and notes use the language of the criteria, or the user's when there are none.

Everything goes in `.story/<slug>/`, the folder `/story` made for this work or a new one named after the issue or branch: `capture/` for working files, `screenshots/`, `evidence.md`. It and the browser's own output stay out of every commit: `capture.py` writes a `.gitignore` of `*` into `.story/` and `.playwright-cli/` where there is none; when it warns that an existing one lets them in, ask the user before going on.

## 1. List what to capture

The words of the request decide how much to do:

- **To look** (the default, also for `/screenshot` with nothing after it): they want to see how the work came out ("ขอดูผลลัพธ์", "แคปแล้ววงมา") and nothing more. Take one image for each page and state the work changed, or exactly what they name; "every scenario" means every state the page can show. Use what changed, such as ticking a new checkbox, so that a state that doesn't work gets its image too. Skip the parts marked *evidence*
- **As evidence**: they name criteria, a spec, an issue, a PR or MR, or `/story`. That wins when both fit, and every part applies

Find the pages from this conversation and everything the branch changed against its base, uncommitted and new files included: follow the changed files up their imports to the routes that show them. List page, state and user.

**Criteria** (*evidence*) come from the first of these that exists:

1. What the user or caller gave: a spec, an issue, a list, named pages
2. `.story/<slug>/spec.md` of this branch
3. The pages and changes you just found. Write the criteria yourself and mark each `(drafted)` in the list and in `evidence.md`, since nobody has agreed to them. Leave that word out of the images: they end up in the PR

**Before/after** is on when the user asks for it. For *evidence* it is also on for a change to existing behavior or display and for a refactor that must look the same, and off for something new, where the before side has nothing to show, and for a one-line copy or style edit, where one image is enough. The user's words (`compare`, `no-compare`) override this. When it is on, read `references/before-after.md` now: it needs the old code running, and once code the app runs is edited that takes a second server, which waits for the user's yes.

**End this step with a message to the user**, before any server or browser starts, so they can name a missing page before the time is spent: `5 images: AC1, AC2, AC3 (drafted from the diff), invoice list before/after`. Go on without waiting for an answer.

## 2. Prepare the app and its data

- Use the app that is already running. If none is, start it the way the repo says, and ask first when the repo's rules restrict that. Stop only what you started
- Use seed or test data. Create the records a state needs and afterwards remove exactly those. Resetting, restoring or reseeding a database for a picture is out: it takes other work with it
- Ask before changing a user's role or a setting to reach a state, and put it back afterwards
- Sign in with the repo's test accounts, one named browser session per user (`playwright-cli -s=teacher open <url>`), and one steps file per user; a saved login from the repo's e2e setup loads with `state-load`

## 3. Capture

Desktop is 1440×900. Add 375×812 when the layout changed or the user asks. Write `.story/<slug>/capture/steps.js` (`mkdir -p` the folder): plain Playwright calls on `page`, plus three helpers.

```js
await page.setViewportSize({ width: 1440, height: 900 });
await open('/invoices');                 // goes there and waits for it to finish loading
await shot('ac1-cancelled-hidden', {     // one image with its caption bar
  caption: 'AC1 — Cancelled invoices are hidden by default',
  marks: [
    { loc: page.getByRole('checkbox', { name: 'Hide cancelled' }), note: 'checked on first open' },
    { loc: page.getByText(/^Total:/), note: 'leaves them out', fit: true },
  ],
});
await pair('01-list', { marks: [] });    // one side of a before/after pair, no caption bar
```

- **`caption`**: the criterion after its id. To look, the page and what to see there: `Invoice list — the total leaves out cancelled invoices`
- **`marks`**: every element that changed or that the criterion talks about, found by role, label or stable text. The note says in a few words what it shows. `fit` rings the text of a full-width block instead of the whole row
- **Nothing to ring**, because the point is that something is absent: caption only
- **Too big for one screen**: take several shots. `full: true` captures the whole page and suits only a page of two or three screens; longer images can't be read
- One image may prove several criteria; its caption names each

```bash
playwright-cli -s=teacher open http://localhost:5173   # first, once per session
python3 <skill-dir>/scripts/capture.py .story/<slug>/capture/steps.js --session teacher --base-url http://localhost:5173
```

It lists what was captured and every problem, and ends with `status: ok`, `partial` (exit 2) or `failed` (exit 1, nothing captured). Fix each problem (a mark that matched nothing, is covered or needs its own shot) and run it again, or explain it in the report. Each run records what it captured, so an image left from an earlier run, such as a renamed shot, never passes for a current one. Inside the project's own e2e tests, use that project's annotation helper instead, with the same rings, notes and caption bar.

**What a screenshot can't show** (API responses, permissions, stored data, migrations, background jobs) gets text: a trimmed sample from a real run against test data, such as a request and its response, a query result or a log line, saved as `screenshots/<name>.md` without tokens, passwords or personal data.

## 4. Check and hand over

1. Look at every image. Retake one whose ring, note or caption points at the wrong thing, or that shows a page still loading, a secret or a real person's data. When the picture is right and the app is wrong, keep it and report the mismatch; a criterion's caption then ends with `(not met)` in its own language
2. `python3 <skill-dir>/scripts/gallery.py .story/<slug>/screenshots` writes `index.html`, one page with the latest runs' images, pairs and text samples, split into Desktop and Mobile and labelled `OK` or with their problems; images from earlier runs are only listed. Deal with anything it reports to check first
3. *Evidence:* write `evidence.md`, one row per criterion, paths relative to the repo:

   | AC | Criterion | Test | Result | Screenshot or sample |
   | --- | --- | --- | --- | --- |
   | AC1 | Cancelled invoices are hidden by default | `e2e/invoices.spec.ts` › AC1 | passed | `.story/124-invoices/screenshots/ac1-cancelled-hidden.png` |
   | AC2 | A teacher can't cancel another school's invoice | none | seen in a real run | `.story/124-invoices/screenshots/ac2.md` |

   `passed` belongs to a test whose output on this code you have read. Without one, the row says how it was checked; with neither test nor sample it is `unverified`
4. Show the user the images (Claude Code: `SendUserFile` when you have it, otherwise a link to each) with a line on what each shows, and the path of `index.html`. Then report what doesn't work, criteria that are drafted or unverified, images you skipped and why, and that your servers, sessions and test records are gone

Images go into a PR only after the user has seen and confirmed them. When they asked for that in the same request, show them, wait for the answer, then call `pr` with the confirmed images and any `evidence.md`. Under `/story`, go back to its next step instead: it still has to verify and commit.
