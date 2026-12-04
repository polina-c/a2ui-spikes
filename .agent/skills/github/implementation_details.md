# Implementation details

The agent keeps this file. [requirements.md](requirements.md) belongs to the user: do not edit it. When the two disagree, requirements.md wins.

## Dashboard

1. The dashboard link in requirements.md opens `gh.md`, a Markdown file in Drive that holds the link to the dashboard itself, a native Google Doc. Read `gh.md` as text to get that link. Edit only the Doc: the Google Docs API refuses to edit Markdown files.
2. To check for changes, read the dashboard as plain text through Drive. Read the full document structure (Docs API `documents.get`) only before an edit, for the positions and the `revisionId`.
3. Send every edit with `writeControl.requiredRevisionId` from a read taken after the last write.
4. To add a note after a paragraph, insert `"\n" + note` just before that paragraph's newline (its `endIndex - 1`). Inserting at the start of the next paragraph can give the note that paragraph's style, such as a heading. Insert from the bottom of the doc up, so earlier positions stay valid.
5. Note format: `agent: Dec 4 10:17 <text>`, with the time from `date "+%b %-d %H:%M"`.
6. Post each note as soon as the step it reports is done (worktree created, review posted), not in one batch at the end. The user follows the progress on the dashboard.

## Watching for user notes

1. User notes start with `user:` in any case (the user writes `User:`).
2. A user note is new when no agent note follows it in the same PR section. Act on it, then answer it with an agent note, which marks it as handled.
3. After the first pass, re-read the dashboard every 5 minutes until the user says stop, with whatever recurring-task mechanism the agent has. Prefer an off-minute schedule, such as `2-59/5 * * * *` in cron syntax.

## Reviews

1. Read the repo's own review skills from the PR worktree first. For a2ui these are `.agents/skills/coding-principles`, `pr-hygiene` and `natural-writing`.
2. Post the review as a comment, not an approval. The recommendation goes on the dashboard, and the user decides.
3. Approve only after a `user: approve` note. Before approving, check that the PR head is still the commit you reviewed.
4. Pin links in review comments to the head commit's SHA, and check that each one resolves before posting.

## Permissions

The agent's permission checks may block approving a PR, or deleting branches and worktrees, when the only instruction is a note on the dashboard. A direct request from the user in the chat has been enough to allow the approval. When an action is blocked, don't look for a way around it: post a note on the dashboard asking the user to confirm in the chat or to do it themselves.

## Cleanup checks

These are checks, not steps: requirements.md doesn't define the cleanup steps yet.

1. A local branch can be deleted without losing anything when its tip is in `origin/main`, or equals (or is an ancestor of) the head of its merged or closed PR, which GitHub keeps as `refs/pull/<n>/head`. Commits that are only merges of main don't count as unique.
2. A worktree can be removed when it has no modified or untracked files, and its ignored files are only build output.
3. Look up each branch's PR with `gh pr list --head <branch> --state all`. On macOS, run it in parallel with `xargs -P 8 -n 1 sh -c '...' _`, not with `-I{}`, which fails on long commands.
