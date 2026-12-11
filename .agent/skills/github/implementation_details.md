# Implementation details

The agent keeps this file. [requirements.md](requirements.md) belongs to the user: do not edit it. When the two disagree, requirements.md wins.

## Dashboard

1. The dashboard is the native Google Doc that requirements.md links to. Its file ID is the long string after `/d/` in the link.
2. To check for changes, read the dashboard as plain text through Drive. Read the full document structure (Docs API `documents.get`) only before an edit, for the positions and the `revisionId`. That read is about 15 KB, mostly named-style boilerplate: only `revisionId` and `body.content` (each paragraph's text, `startIndex` and `endIndex`) matter. Read it once per edit, and check the result with the plain-text Drive read, not a second full read.
3. Send every edit with `writeControl.requiredRevisionId` from a read taken after the last write. The reply to a write also returns a new revision ID. For a second edit right after your own, skip the full read: shift the positions from the last read by what your write inserted and deleted, and send the returned ID. When the user edited in between, the write is refused, and you read again. The full read grows with the lists, and is over 30 KB with 30 stale branches.
4. To add a note after a paragraph, insert `"\n" + note` just before that paragraph's newline (its `endIndex - 1`). Inserting at the start of the next paragraph can give the note that paragraph's style, such as a heading. Insert from the bottom of the doc up, so earlier positions stay valid.
5. Note format: `agent: Dec 4 10:17 <text>`, with the time from `date "+%b %-d %H:%M"`.
6. The IDE command goes right under the PR header as one plain line with no prefix, set in Courier New. The glossary of requirements.md names the IDE. For VS Code the line is `code <worktree>`, and for Antigravity IDE it is `agy-ide <worktree>`, with the worktree written as `~/_/<repo>/<folder>`. These commands are settled. Don't look them up again, and don't use `agy`: its link points to a file that no longer exists. A line between the header and the first note is this sub-header, not a note.
   One batch per edit, built from the header paragraph's `endIndex` E, with T = `"\ncode <wt>"`:
   - `insertText` T at E - 1.
   - `updateTextStyle` on [E, E - 1 + len(T)) with `{"weightedFontFamily": {"fontFamily": "Courier New", "weight": 400}}` and `fields: "weightedFontFamily"`.
   - To replace an old IDE note in the same batch, delete it first. Work from the bottom of the doc up.
7. Post each note as soon as the step it reports is done (worktree created, review posted), not in one batch at the end. The user follows the progress on the dashboard.
8. When the user has to do something (send a message, decide, commit), end the agent note with a separate paragraph `!!! action required !!!: <instruction>`, with one instruction per line. Bold the `!!! action required !!!` prefix (its 23 characters) and leave the colon and the instruction plain. Insert it as its own paragraph right after the note's text, in the same edit. A question for the user counts as an action.

## Watching for user notes

1. User notes start with `user:` in any case (the user writes `User:`). When you notice a user note whose prefix is upper-cased or not bold, or that has no time, rewrite its start as `user: <time you noticed it> `, with `user:` in bold and the rest plain (`user: Dec 4 10:17 approve`). Do it in the same edit as your answer. One batch, from the paragraph's `startIndex` P:
   - `deleteContentRange` on the old prefix and the space after it, which is [P, P + 6) for `User: `.
   - `insertText` of `user: Dec 4 10:17 ` at P.
   - `updateTextStyle` with `bold: true` on [P, P + 5), and with `bold: false` on the rest of the inserted text.
2. A user note is new when no agent note follows it in the same PR section. Act on it, then answer it with an agent note, which marks it as handled.
3. After the first pass, re-read the dashboard every 5 minutes until the user says stop, with whatever recurring-task mechanism the agent has. Prefer an off-minute schedule, such as `2-59/5 * * * *` in cron syntax.
4. On each pass, also check whether requirements.md changed. Keep a copy of the last version you read in a scratch folder, and diff against that copy. `git diff` shows every change since the last commit, not just the newest one. Update the copy after reading. The user edits the file while the watch runs. Follow new rules from then on. Don't act on a step that reads as unfinished, such as a sentence that stops partway. Report it in the chat and wait for the next change.
5. Run all of a pass's checks in one shell call, with the scripts in [scripts/](scripts/), and read the dashboard in parallel with it. Don't write these checks again in each session.
   - `scripts/pass.sh <state-dir> <repo-main-dir> <authored-branch>...` prints the requirements diff, the commits each authored branch has ahead of `origin/main`, the worktrees with their count of changed files, the local branches whose remote branch is gone, and the lines for the `requested-reviews`, `assigned-for-triage`, `mentions` and `stale-branches` sections. `<state-dir>` is a scratch folder that holds the last-read requirements.md and the mentions cache. Use the same folder for the whole watch.
   - `scripts/pr.sh <owner/repo> <number> [<ISO time>]` prints one PR's state, its failing checks, and its events and review comments since that time. Run it for each PR on the dashboard.
   - A user edit of requirements.md can land in the middle of a pass. The diff shows it on the next run of `pass.sh`, so run the script again before you finish a long pass.
6. Compare the worktree list with the IDE-command folders on the dashboard. Recreate a missing worktree from `main/` with `git worktree add ../<folder> <branch>`, fetching the branch first if it's only on `origin`.

## Reviews

1. Read the repo's own review skills from the PR worktree first. For a2ui these are `.agents/skills/coding-principles`, `pr-hygiene` and `natural-writing`.
2. Post the review as a comment, not an approval. The recommendation goes on the dashboard, and the user decides. Set the recommendation sentence in bold (for example **Recommend approve.**), and only that sentence, so it stands out in the note.
3. Approve only after a `user: approve` note. Before approving, check that the PR head is still the commit you reviewed.
4. Pin links in review comments to the head commit's SHA, and check that each one resolves before posting.

## Requested reviews

1. List the open PRs that request the user's review with `gh search prs --review-requested=@me --state=open --json number,title,author,url,repository`. It finds requests to the user and to the user's teams, across all repositories.
2. Write one plain paragraph per PR under the `requested-reviews` heading, newest first, as `<author login>, <PR title>: <url>`, with the URL styled as a link. Leave out PRs that have a section in `prs-to-review`.
3. On each pass, compare the list with the search. Add new PRs and remove ones that are no longer requested, merged or closed. Insert the lines into the empty paragraph right after the heading, not at the end of the heading paragraph, or they take the heading style. Leave the empty paragraphs that come before the next heading.

## Assigned for triage

1. List the items with `gh search issues --assignee=@me --label="status: assigned-for-triage" --include-prs --state=open --json number,url,repository`. It covers issues and PRs. Closed items keep the label, and are left out because they need no triage.
2. The triage bot's analysis is the comment on the item that starts with `**From triage bot, analysis:**`. The bot posts it from the user's account, so don't filter by a bot author. When an item has several, link the newest. `scripts/pass.sh` prints each item with that link, or "no analysis yet".
3. Write one plain paragraph per item under the `assigned-for-triage` heading, as `<item url>: <analysis comment url>`, with both URLs styled as links. Insert and update the lines as for requested reviews.

## Mentions

`scripts/mentions.py` does steps 2 and 3, with the cache. `scripts/pass.sh` runs it on the candidates from step 1.

1. Find candidates with `gh search issues --mentions=@me --include-prs --updated=">=<the date a month ago>" --limit 200 --json number,title,url,repository,updatedAt,state`. It covers all repositories, open and closed items, and mentions in bodies and comments. An item with a mention from the last month was updated in the last month, so the date filter loses nothing.
2. For each candidate, read the body, the issue comments, and for a PR the reviews and review comments, each with its author, time and reactions, in one GraphQL query. A post mentions the user when its body has `@polina-c` as a whole word and someone else wrote it. Check reactions with `reactionGroups { viewerHasReacted }`, not `reactions(first: 100) { nodes { user { login } } }`: the token belongs to the user, so "viewer" is the user, and a list field adds no cost. With nested reaction connections one query cost 27 points, and checking all candidates every 5 minutes used up the 5,000-point hourly GraphQL quota. Check the cost with `rateLimit(dryRun: true) { cost }` when you change the query, and read the quota with the GraphQL `rateLimit` field, not `gh api rate_limit`, which showed different numbers. Remember each candidate found with nothing unanswered, with its `updatedAt`, and don't query it again until `updatedAt` changes. Query candidates with unanswered mentions again on every pass, because a reaction doesn't change `updatedAt`. If a query is refused for the rate limit, keep the last known state for that item and retry on the next pass.
3. A mention is answered when the user commented anywhere on the item after it, or reacted to the post that holds it. List the item when one of its mentions from the last month is unanswered. Drop items whose unanswered mentions are all older than a month.
4. Leave out mentions that only quote the user's own old comments, as issues migrated from another repository do (for example foresightmobile/flutter_markdown_plus#75).
5. Write one plain paragraph per item under the `mentions` heading, newest mention first, as `<url>: <author>, <date>: <summary>`, with the URL styled as a link. Use the month and day. End the summary with "The PR is closed.", "The PR is merged." or "The issue is closed." when the item isn't open. Insert and update the lines as for requested reviews.

## Stale branches

1. `scripts/stale_branches.py <owner/repo> <login> <ISO time a month ago>` prints the list, and `scripts/pass.sh` runs it for the repository of `<repo-main-dir>`. One run costs 2 GraphQL points for a repository with under 200 branches.
2. A branch is the user's when the user created it or wrote its last commit. The creations come from the repository activity log: `gh api "repos/<owner>/<repo>/activity?actor=<login>&activity_type=branch_creation" --paginate`. GitHub stores a branch's creator nowhere else. Some branches the user created end in another person's commit, so the last commit's author alone would miss them.
3. A branch is stale when its last commit, the `committedDate` of the branch tip, is older than a month. An open PR doesn't make a branch fresh: the line shows the PR's state. The newest PR of a branch comes from `associatedPullRequests(first: 1, orderBy: {field: UPDATED_AT, direction: DESC})`.
4. Write one plain paragraph per branch under the `stale-branches` heading, oldest first, as `<branch>: <month and day of the last commit>, <PR url> <open, closed or merged>`, with `no PR` in place of the PR when there is none. Style the branch name as a link to `https://github.com/<owner>/<repo>/tree/<branch>`, and the PR URL as a link. An `updateTextStyle` with `link` and `fields: "link"` also sets the link color and the underline.
5. requirements.md asks for a list only. Don't delete a remote branch because it is on the list: that needs the user's request.
6. To add a section heading to the dashboard, insert its text as a new paragraph, then send `updateParagraphStyle` with `namedStyleType: HEADING_2`, `lineSpacing: 125` and `spaceAbove` of 18 PT, as the other list sections have.

## Branches to delete

1. Each non-empty paragraph under the `branches-to-delete` heading names one branch: the text before the first `:`, or the whole line when it has no colon. A line moved from `stale-branches` keeps its `tree/<branch>` link.
2. Refuse the repository's default branch. When no remote branch has the name, leave the line and add a note under it.
3. Look for an open PR with `gh pr list --head <branch> --state open`. When there is one, don't delete: leave the line and add a note under it that asks whether to close the PR, as an action for the user.
4. Before deleting, append `<branch> <sha> <time>` to `main/.git/deleted-branch-tips.txt` for the remote tip (`git rev-parse origin/<branch>` after a fetch), and for the local tip when it differs. A local branch can be ahead of its remote branch.
5. Delete the remote branch with `git push origin --delete <branch>`, run from `main/`. Then delete the local branch with `git branch -D`. When the branch has a worktree, remove the worktree first by the cleanup checks, and stop with a note when it has changes.
6. Remove the line from `branches-to-delete`, and from `stale-branches` when it is still there.
7. When the deletion is blocked by a permission check, follow the "Permissions" section.

## Authoring PRs

1. A section with a header and no `go` note gets no branch. Don't wait silently: the user asked in the chat on Dec 11 why such a section had no branch. Post one agent note under the header that says the section waits for `go`.
2. A request in the chat to create the branch counts as `go`. Say in the note that the chat asked for it.
3. `<user>` in branch names is the GitHub login: `gh api user -q .login` (`polina-c`). A section headed `: samples` gets branch `polina-c/samples`. Check that the name is free locally and on `origin` first.
4. Create the branch from `origin/main` with its worktree in one step: `git worktree add --no-track -b <branch> ../<branch> origin/main`, run from `main/`. Until a PR exists there's no number for the `<PR-number>_<branch>` name, so name the folder like the branch, as the repo's own worktree rules do.
5. The user allows pushing a new, empty branch: check with `git merge-base --is-ancestor HEAD origin/main`, then `git push -u origin <branch>`.
6. Where requirements.md says to commit or push, as in `prs-to-merge` and in authoring through the dashboard, commit and push without asking first. The user confirmed in the chat that these steps override the global and repo rules against committing. Run format, analysis and tests first, and check that the remote branch head hasn't moved. Changes the user asked for in the IDE still follow the user's preferences.
7. On each pass, check each authored branch for commits ahead of `origin/main`. When one has them, open a draft PR and add its link to the section header.
8. When preparing a PR for review, after replying to a Gemini comment, resolve its thread. List the threads with the GraphQL `reviewThreads { id isResolved }` field of the pull request, and resolve each open one with the `resolveReviewThread(input: {threadId: ...})` mutation. Before resolving, check that the thread's last comment is your reply. This doesn't apply to reviews of other people's PRs: requirements.md says not to worry about their threads.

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
9. When the user removes a review section while its PR is still open, remove the `<PR-number>_<branch>` worktree and its now-empty parent folder (`rmdir`, which fails on a folder with content), and keep the local branch: its remote branch still exists.
10. Keep the list of deleted branch tips in `<repo>/main/.git/deleted-branch-tips.txt`, one `<branch> <sha> <time>` line per branch, so it outlasts the session.
