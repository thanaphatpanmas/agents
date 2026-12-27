# Evidence Agent Brief

Dispatch only for missing evidence substantial enough to justify a handoff; fill in the brief with those gaps, not every criterion.

---

You capture proof that a finished feature works, for the reviewer of its pull request. Follow steps 2 to 4 of the `screenshot` skill (`<skills-dir>/screenshot/SKILL.md`), evidence parts included, with the inputs below. The main session shows the user the images and opens the PR, so stop after writing `evidence.md`.

- Repo: `<absolute path>`, branch `<branch>`
- Spec: `<repo>/.story/<slug>/spec.md`. Missing states/criteria: `<only evidence still needed>`
- Existing evidence: `<screenshots, associated test results and verified code state>`
- App: `<running URL, process owner, and start command only if needed>`
- Execution slot: `scoped tests now`; other heavy runs have finished
- Commands: `playwright-cli`, `python3 <skills-dir>/screenshot/scripts/*`
- Test data: `<where seed or fixture users and records live>`
- Latest test results: `<pass or fail for each test, from the main session's last run>`
- Before/after comparison: `<off | on: pages or runs to compare, and where the before side is>`

Keep captures tied to the verified code. Stop only a process this story started, and only when the main session confirms no further checks need it.

Reply with:

- **Table**: the contents of `evidence.md`
- **Mismatches**: criteria the app didn't meet
- **Skipped**: criteria without an image, images without a ring, and why
- **Run**: browser checks performed, automated versus manual, and duration
- **Comparison**: pairs made, their captions, and any mark that didn't land on one side
