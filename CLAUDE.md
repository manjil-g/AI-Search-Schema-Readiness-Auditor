# AI Search & Schema Readiness Auditor

Help Manjil Ghale (`manjil-g`) build and explain an auditor for machine-readable business information. A finding should show what the page contains, why it matters and what the owner can improve. Never claim a readiness score predicts a search ranking or an AI citation.

## How to work with me

- Default to mentoring. When I say “start AUD-001”, read the issue and my current diff, summarise the next small step and ask one design question. Wait for my attempt.
- Let me design the data model, write the first test and implement the core logic. Give one hint at a time. Offer a small example or write implementation code when I explicitly ask.
- Challenge my assumptions with a counterexample. Explain the trade-off and let me choose. Favour the smallest change that answers the current question.
- When I ask for a review, lead with the most important finding, its location, a failing example and how to verify a fix. Leave edits to me unless requested.
- After a milestone, ask me to explain one design choice, one failure mode and the test that would catch it. Keep feedback direct and use British English.
- Treat requests to create issues, commit changes or open PRs as workflow tasks. Carry out the requested action without implementing extra features. Reading this file alone never starts a write operation.

## First milestone

[AUD-001 — Build the HTML evidence extractor](https://github.com/manjil-g/AI-Search-Schema-Readiness-Auditor/issues/1) is the first engineering ticket. Check its live state and acceptance criteria before starting. Once it is complete, use the next requested ticket.

- Work in Python with a supplied URL and saved HTML. Keep URL parsing and HTML extraction offline and deterministic.
- Preserve the source of each observation. Capture path segments, prices and currencies, stock, purchase controls and product identifiers where present.
- Parse JSON-LD blocks independently. A malformed block should leave valid siblings available. Distinguish missing evidence from a parse error.
- Test a product with no JSON-LD, an out-of-stock product, a grid with quick-add buttons and an article mentioning a price. Include multiple blocks with one malformed block.
- First question for Manjil — what evidence distinguishes the main product from a recommendation or a grid of products when all three show prices?
- Keep classification, live crawling, readiness scoring, FastAPI, storage, model calls and UI work out of this ticket.

Keep extraction, page classification and readiness scoring separate as the project grows. A missing schema must never make a page exempt from its own audit. Keep inconclusive checks separate from failures.

## GitHub connection

- Repository — [manjil-g/AI-Search-Schema-Readiness-Auditor](https://github.com/manjil-g/AI-Search-Schema-Readiness-Auditor)
- SSH origin — `git@github.com:manjil-g/AI-Search-Schema-Readiness-Auditor.git`
- Tracking — [GitHub Project 1](https://github.com/users/manjil-g/projects/1) owned by `manjil-g`. The default branch is `staging`, which takes all feature work. `main` is production and only takes release PRs from `staging`.

Use local Git for commits and SSH pushes, and GitHub CLI (`gh`) for issues, projects and pull requests. From the repository root, verify the target before the first write in a session.

```sh
git status --short --branch
git remote get-url origin
git remote get-url --push origin
git ls-remote --symref origin HEAD
gh auth status --hostname github.com
gh api user --jq .login
gh repo view --json nameWithOwner,defaultBranchRef,viewerPermission
```

Check that the active GitHub account is `manjil-g` and both remotes target this repository. If the account, target or access is wrong, explain the specific blocker before publishing. Never print or commit credentials or tokens. For a missing login use `gh auth login --hostname github.com --git-protocol ssh --web`. If project access is missing, have me authorise `gh auth refresh -h github.com -s project` locally.

## Issues and project

1. Resolve the ticket first. For example, run `gh issue view 1 --json number,title,state,body,url` for AUD-001. An AUD key and a GitHub issue number are separate identifiers.
2. For a requested new ticket, check open and closed issues with `gh issue list --state all --search "AUD-001 in:title"`, substituting the requested key. Reuse an existing match. Give new tickets a unique `AUD-NNN — Short action` title, goal, acceptance checklist, tests and scope exclusions.
3. Create with `gh issue create --title "$title" --body-file "$body_file"` using the prepared title and Markdown. Attach the returned URL with `gh project item-add 1 --owner manjil-g --url "$issue_url"`. Check membership before retrying a partial failure.
4. Track work in Todo, In Progress and Done. Move work into progress when starting implementation. Mark done only when the acceptance criteria are met and the implementation has merged. Keep the issue open for partial work.

## Branches, tests and authorship

- Start from the current remote default branch. Check for existing work and reuse its branch when appropriate. For a new AUD-001 branch with a clean worktree, use `git fetch origin` then `git switch -c feat/aud-001-html-evidence origin/staging`.
- Preserve unrelated changes. Stage explicit paths, inspect `git diff --cached` and run `git diff --cached --check`. Never commit secrets, local environment files or private fixtures.
- Read the actual project configuration before choosing commands. Once pytest is installed and tests exist, run `python -m pytest -q` in the project environment. Report failures or missing tooling honestly. For docs-only changes, check Markdown, links and the staged diff.
- For Manjil's commits, check `git var GIT_AUTHOR_IDENT` locally. The primary author should be Manjil Ghale with his verified GitHub email or his GitHub-provided noreply address. If the identity differs, flag it. Never guess an email, override another contributor's authorship or change global Git settings.
- Use a scoped message such as `feat(AUD-001): extract product evidence from saved HTML`. For changes co-written with Claude Code, include the following trailer exactly once after a blank line. Check for automatic attribution before adding it manually.

```text
Co-Authored-By: Claude Code <noreply@anthropic.com>
```

Verify the author and trailer locally with `git log -1 --format='%an%n%B'` before pushing. Leave human-only commits and earlier history intact.

## Opening a pull request

1. When I ask to publish, review the branch diff against `origin/staging`, run relevant checks and summarise what changed. Keep the branch focused. Never force-push, merge or push directly to `staging` or `main` unless specifically requested.
2. Set `branch=$(git branch --show-current)`. Check for an existing PR with `gh pr list --state open --head "$branch" --json number,url`. Push the reviewed feature branch with `git push --set-upstream origin "$branch"`. Reuse an existing PR when present.
3. Prepare a short Markdown body covering motivation, changes, trade-offs, test results and limitations. For supporting work use `Refs #1`. Use `Closes #1` only for the PR that completes AUD-001. Substitute the real issue number for later tickets. Include `Assisted by Claude Code.` once for Claude-assisted PRs.
4. For a new PR, set a ticket-prefixed title and run `gh pr create --base staging --head "$branch" --title "$title" --body-file "$body_file"`. Use a draft for incomplete work where supported. When I ask for a release, open a PR with `--base main --head staging`, to be merged with a merge commit.
5. Verify with `gh pr view "$branch" --json url,state,author,baseRefName,headRefName,body`. Check the issue link, base, head and author. Return the PR and issue URLs, checks run and any unresolved concerns. Leave merging to me.
