# Implementation details

The agent keeps this file. [requirements.md](requirements.md) belongs to the user: do not edit it. When the two disagree, requirements.md wins.

## Dashboard

1. The dashboard is the native Google Doc that requirements.md links to. Its file ID is the long string after `/d/` in the link.
2. To check for changes, read the dashboard as plain text through Drive. Read the full document structure (Docs API `documents.get`) only before an edit, for the positions and the `revisionId`. That read is about 15 KB, mostly named-style boilerplate: only `revisionId` and `body.content` (each paragraph's text, `startIndex` and `endIndex`) matter. Read it once per edit, and check the result with the plain-text Drive read, not a second full read.
3. Send every edit with `writeControl.requiredRevisionId` from a read taken after the last write.
4. To add a note after a paragraph, insert `"\n" + note` just before that paragraph's newline (its `endIndex - 1`). Inserting at the start of the next paragraph can give the note that paragraph's style, such as a heading. Insert from the bottom of the doc up, so earlier positions stay valid.
5. Note format: `agent: Dec 4 10:17 <text>`, with the time from `date "+%b %-d %H:%M"`.
6. IDE commands go right under the PR header as two plain lines with no prefix, set in Courier New: `code <worktree>` for VS Code and `agy-ide <worktree>` for Antigravity IDE, with the worktree written as `~/_/<repo>/<folder>`. These commands are settled. Don't look them up again, and don't use `agy`: its link points to a file that no longer exists. Lines between the header and the first note are these sub-headers, not notes.
   One batch per edit, built from the header paragraph's `endIndex` E, with T = `"\ncode <wt>\nagy-ide <wt>"`:
   - `insertText` T at E - 1.
   - `updateTextStyle` on [E, E - 1 + len(T)) with `{"weightedFontFamily": {"fontFamily": "Courier New", "weight": 400}}` and `fields: "weightedFontFamily"`.
   - To replace an old IDE note in the same batch, delete it first. Work from the bottom of the doc up.
7. Post each note as soon as the step it reports is done (worktree created, review posted), not in one batch at the end. The user follows the progress on the dashboard.

## Watching for user notes

1. User notes start with `user:` in any case (the user writes `User:`). When you notice a user note without a time, add the time you noticed it after the prefix (`User: Dec 4 10:17 approve`), in the same edit as your answer. For text that occurs exactly once, `replaceAllText` with the paragraph's full text is the simplest edit, and needs no revision guard.
2. A user note is new when no agent note follows it in the same PR section. Act on it, then answer it with an agent note, which marks it as handled.
3. After the first pass, re-read the dashboard every 5 minutes until the user says stop, with whatever recurring-task mechanism the agent has. Prefer an off-minute schedule, such as `2-59/5 * * * *` in cron syntax.
4. On each pass, also check whether requirements.md changed. Keep a copy of the last version you read in a scratch folder, and diff against that copy. `git diff` shows every change since the last commit, not just the newest one. Update the copy after reading. The user edits the file while the watch runs. Follow new rules from then on. Don't act on a step that reads as unfinished, such as a sentence that stops partway. Report it in the chat and wait for the next change.
5. Run all of a pass's local checks in one shell call: the requirements diff, plus `git fetch` and `git rev-list --count origin/main..origin/<branch>` for each authored branch, plus `test -d` on each IDE-command folder on the dashboard. Read the dashboard in parallel with it. Recreate a missing worktree from `main/` with `git worktree add ../<folder> <branch>`, fetching the branch first if it's only on `origin`.

## Reviews

1. Read the repo's own review skills from the PR worktree first. For a2ui these are `.agents/skills/coding-principles`, `pr-hygiene` and `natural-writing`.
2. Post the review as a comment, not an approval. The recommendation goes on the dashboard, and the user decides.
3. Approve only after a `user: approve` note. Before approving, check that the PR head is still the commit you reviewed.
4. Pin links in review comments to the head commit's SHA, and check that each one resolves before posting.

## Authoring PRs

1. `<user>` in branch names is the GitHub login: `gh api user -q .login` (`polina-c`). A section headed `: samples` gets branch `polina-c/samples`. Check that the name is free locally and on `origin` first.
2. Create the branch from `origin/main` with its worktree in one step: `git worktree add --no-track -b <branch> ../<branch> origin/main`, run from `main/`. Until a PR exists there's no number for the `<PR-number>_<branch>` name, so name the folder like the branch, as the repo's own worktree rules do.
3. The user allows pushing a new, empty branch: check with `git merge-base --is-ancestor HEAD origin/main`, then `git push -u origin <branch>`. Commits, and pushes that carry commits, still need the user's go-ahead each time.
4. On each pass, check each authored branch for commits ahead of `origin/main`. When one has them, open a draft PR and add its link to the section header.

## Permissions

The agent's permission checks may block approving a PR, or deleting branches and worktrees, when the only instruction is a note on the dashboard. A direct request from the user in the chat has been enough to allow the approval. When an action is blocked, don't look for a way around it: post a note on the dashboard asking the user to confirm in the chat or to do it themselves.

## Cleanup checks

requirements.md defines when to delete worktrees and branches. These are the checks that keep that safe.

1. Remove a worktree with plain `git worktree remove`, never `--force`. It refuses when there are modified or untracked files, and the branch stays, so no commit is lost. Skip any worktree with changes and ask the user about it in the chat.
2. A local branch can be deleted without losing anything when its tip is in `origin/main`, or equals (or is an ancestor of) the head of its merged or closed PR, which GitHub keeps as `refs/pull/<n>/head`. Commits that are only merges of main don't count as unique. When the author rebased, `git cherry refs/remotes/pr/<n> <branch>` marks each commit with an equivalent upstream with `-`. A reviewed PR's local branch often holds the version you reviewed, which the author then amended. Once that PR has merged, the old version is not the user's work and can go: compare it with the PR head first.
3. A worktree can be removed when it has no modified or untracked files, and its ignored files are only build output.
4. Look up each branch's PR with `gh pr list --head <branch> --state all`. On macOS, run it in parallel with `xargs -P 8 -n 1 sh -c '...' _`, not with `-I{}`, which fails on long commands.
5. To find branches whose remote branch was deleted, run `git fetch --all --prune`, then list `git for-each-ref --format='%(refname:short)|%(upstream:track)|%(worktreepath)' refs/heads` and take the `[gone]` rows. A branch without an upstream never had a remote branch, so this rule doesn't cover it. A branch checked out in a worktree can't be deleted until the worktree goes.
6. Fetch the PR heads with `git fetch origin +refs/pull/<n>/head:refs/remotes/pr/<n>` (one fetch, all refspecs), run check 2, then delete with `git branch -D`. Save each deleted tip SHA to a file first, so a branch can be restored. Afterwards delete the `refs/remotes/pr/*` refs with `xargs -n 1 git update-ref -d`: `update-ref` takes one ref per call.
7. Write multi-step shell checks as bash scripts in a scratch file. The default shell may be zsh, which doesn't split an unquoted `$var` into words.
8. When a PR on the dashboard merges or closes, post a note saying so. Its worktree and branch go once the user removes the section.
