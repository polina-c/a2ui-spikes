# Requirements for agent

## Dashboard

1. Interact with user via dashboard at https://docs.google.com/document/d/1QKU9wwnhL2nxDay-AIKW-RclwrQbq3DnansmpyYSCgs (a native Google Doc: the Docs connector can't edit Markdown files stored in Drive).
2. Work with sections 'prs-to-review' and 'prs-to-land'. Each one contain set of per-PR sub-sections.
3. PR sections are headed with '<note>: [<link-to-pr>][, ][<branch-name>]'.
4. After the header user and agent are adding very short notes (status/questions/instructions), prefixing them with '<agent: |user: >'.
5. Agent prefixes theiits notes with day and time.
5. If user or agent want deeper discussion, they will open IDEs(vscode) and continue discussion here.
6. After creating worktree, agent should add commands to open IDE for the worktree.
7. Agent posts each note as soon as the step it reports is done (worktree created, review posted), not in one batch at the end, so the user can follow the progress.
8. Agent watches the dashboard for user notes (prefix 'user:', any case). A user note is new when no agent note follows it in the same PR section. Agent acts on each new user note, then answers it with an agent note, which marks it as handled.

## Workflow

When user starts the skill, start:

1. Acting on each PR in dashboard, pushing it forward.
2. Cleaning up local branches and worktrees
3. Watching the dashboard for new user notes (see Dashboard item 8) until the user says stop: re-read it every 5 minutes. In Claude Code, schedule the check with CronCreate. Its jobs live only in the current session.

Claude Code's auto mode has blocked `gh pr review --approve` and deleting branches or worktrees. When it blocks an action, post a note on the dashboard asking the user to do it or to allow it in settings.

## Clones

1. Clone repository to ~/_/<repo-name>/main. 
2. If the user have permissions to create branches on the repo, it should be cloned directly, otherwise fork should be used/created.

## Worktrees

1. When working with a PR, create a worktree named '<PR-number>_<branch-name>' in '~/_/<repo-name>/'
2. If it is not the user's PR, prefix the name with '_'.

## Review PRs

For PRs that need review:
0. When started reviewing, post note 'started' to dashboard.
2. Review the PR, post comments to it, and give recommendation on dashboard if the PR should be approved.
1. Create worktree and post command to open IDE for it, to Dashboard.
3. When author requested another round, repeat and give status and recommendation again.
4. Review comments:
  - Do not ask to split PRs.

## Land authored PR

TODO: add steps

## Land reviewed PR

TODO: add steps
