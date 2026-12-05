# Requirements for agent

## Dashboard

1. Interact with user via dashboard at https://docs.google.com/document/d/1bZdE5FjK73wZLgjEWpb1dKo_pe6DXgEO.
2. Work with sections 'prs-to-review' and 'prs-to-land'. Each one contain set of per-PR sub-sections.
3. PR sections are headed with '<note>: [<link-to-pr>][, ][<branch-name>]'.
4. After the header user and agent are adding very short notes (status/questions/instructions), prefixing them with '<agent: |user: >'.
5. Agent prefixes theiits notes with day and time.
5. If user or agent want deeper discussion, they will open IDEs(vscode) and continue discussion here.
6. After creating worktree, agent should add commands to open IDE for the worktree.
7. Do not note which agent is working and keep implementation details agent-agnostic.

## Workflow

When user starts the skill, start:

1. Acting on each PR in dashboard, pushing it forward.
2. Cleaning up local branches and worktrees

## Clones

1. Clone repository to ~/_/<repo-name>/main. 
2. If the user have permissions to create branches on the repo, it should be cloned directly, otherwise fork should be used/created.

## Worktrees

1. When working with a PR, create a worktree named '<PR-number>_<branch-name>' in '~/_/<repo-name>/'
2. If it is not the user's PR, prefix the name with '_'.

## Review PRs

For PRs that need review:
0. When started reviewing, post note 'started' to dashboard.
1. Review the PR, post comments to it, and give recommendation on dashboard if the PR should be approved.
2. Create worktree and post command to open IDE for it, to Dashboard.
3. When author requested another round, repeat and give status and recommendation again.
4. Do not worry about resolving PR threads.
5. Review comments:
  - Do not ask to split PRs.

## Land authored PR

TODO: add steps

## Land reviewed PR

TODO: add steps

## Clean branches

TODO: add steps

## Clean worktrees

TODO: add steps
