# Requirements for agent

## Dashboard

1. Interact with user via dashboard at https://docs.google.com/document/d/1bZdE5FjK73wZLgjEWpb1dKo_pe6DXgEO.

2. The dashboard contains sections (described in [workflow](#workflow)). Each section contains a set of per-PR sub-sections, separated by empty line.

3. PR sections are headed with '<note>: [<link-to-pr>][, ][<branch-name>]'.

4. After the header user and agent are adding very short notes (status/questions/instructions), prefixing them with '<agent: |user: >'.

5. Agents prefixes all notes with day and time the note is created/noticed.

6. If user or agent want deeper discussion, they will open IDE (vscode or antigravity) and continue discussion here.

7. After creating worktree, agent should add a command to open IDE for the worktree, to the dashboard.

8. Do not note which agent is working and keep implementation details agent-agnostic.

## Workflow

When user starts the skill, start acting on sections in dashboard, pushing it forward as specified.

See per-section details below. If details are under construction marked with TODO, do not guess them.

When startd working on a PR, note 'started' to the dashboard.

## Glossary for this skill

- post: write on PR
- note: write on dashboard, to the PR section

### Section `prs-to-review`

For PRs that need review:

1. Review the PR, post the review comments, and note recommendation if the PR should be approved.
2. Create worktree and note command to open IDE for it.
3. When author requested another round, repeat, noting status and recommendation again.
4. Do not worry about resolving PR threads.
5. Review comments:
  - Do not request to split PRs, in review comments. Instead, confirm with user in notes.

### Section `prs-to-author`

TODO: add steps

### Section `prs-to-merge`

TODO: add steps

### Section `requested-reviews`

TODO: add steps

## Technical details

### Clones

1. Clone repository to ~/_/<repo-name>/main. 
2. If the user have permissions to create branches on the repo, it should be cloned directly, otherwise use/create a fork.

### Worktrees

1. When working with a PR, create a worktree named '<PR-number>_<branch-name>' in '~/_/<repo-name>/'
2. If it is not the user's PR, prefix the name with '_'.
3. Delete all worktrees, that are not used for PRs, referenced in the dashboard.

### Branches

1. When creating a branch to new PR, name it '<user>/<short-name-specified-by-user>', and push it to remote immediately.
2. Delete branch as soon as branch on remote is deleted.

