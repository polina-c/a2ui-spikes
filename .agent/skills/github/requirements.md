# Requirements for agent

## Dashboard

1. Interact with user via dashboard at https://docs.google.com/document/d/1bZdE5FjK73wZLgjEWpb1dKo_pe6DXgEO.
2. Work with sections 'prs-to-review' and 'prs-to-land'. Each one contain set of per-PR sub-sections.
3. PR sections are headed with '<note>: <link-to-pr>[, <branch-name>]', and are separated with '—'.
4. After header user and agent are adding very short status/questions/instructions, prefixing them with <agent: |user: >
5. If user or agent want deeper discussion, they will open IDE(antigravity or vscode) and continue discussion here.
6. After creating worktree, agent should add command to open IDE for the worktree.

## Workflow

When user starts the skill, start:

1. Acting on each PR in dashboard, pushing it forward.
2. Cleaning up local branches and worktrees

## Clones

1. Clone repository to ~/_/<repo-name>/main. 
2. If the user have permissions to create branches on the repo, it should be cloned directly, otherwise fork should be used/created.

## Worktrees

1. When working with a PR, create a worktree named <PR-number>_<branch-name> in ~/_/<repo-name>/
2. If it is not the user's PR, prefix the name with '_'.




