# Requirements for agent

## Glossary

**address comments**:
  - verify if a comment makes sense
  - if yes, follow recommendation, and reply details
  - if no, explain why in reply

**IDE**: VS Code

**open PR**:
  Open IDE for the PR in the related worktree and branch.

**save**:
  Save changes by committing and pushing them to upstream remote. 

## Dashboard

1. Interact with user via dashboard at https://docs.google.com/document/d/1QKU9wwnhL2nxDay-AIKW-RclwrQbq3DnansmpyYSCgs/edit?tab=t.0.

2. The dashboard contains sections (described in [workflow](#workflow)). Each section contains a set of per-PR sub-sections, separated by empty line.

3. PR sections are headed with '<note>: [<link-to-pr>][, ][<branch-name>]: <very short status>'. The header is styled 'Heading 3', so that each PR section can be collapsed. Sections are 'Heading 2'. Collapsing works because the dashboard is pageless.
  - When user adds a header, style it 'Heading 3' as soon as you see it.
  - Keep the status up to date, so that a collapsed section still shows what is going on. Start it with '!!!' when an action is required from user.

4. After the header user and agent are adding very short notes (status/questions/instructions), prefixing them with '<agent: |user: >', bolded, lower-cased (correct if upper-cased).

5. Agents prefixes all notes with day and time the note is created/noticed.

6. If user or agent want deeper discussion, they will open IDE and continue discussion here.

7. After creating worktree, agent should add a command to open IDE for the worktree, to the PR section on dashboard, as sub-header, with font 'Courier New'. 

8. If worktree does not exist locally, recreate it.

9. Do not note which agent is working and keep implementation details agent-agnostic.

10. If PR header contains "P1", prioritize it

11. On the top update `Last check: <start> <in-process|done>`

## Glossary for this skill

- post: write on PR
- note: write on dashboard, to the PR section

## Workflow

When user starts the skill, start acting on sections in dashboard, pushing it forward as specified.

See per-section details below. If details are under construction marked with TODO, do not guess them.

When started working on a PR, note 'started' to the dashboard.

If name of workflow and branch are different, write them as `<workflow>/<branch>` in the section header.

### Section `prs-to-review`

For PRs that need review:

1. Review the PR, post the review comments, and note recommendation if the PR should be approved, in bold.
2. Create worktree and note command to open IDE for it.
3. When author requested another round, repeat, noting status and recommendation again.
4. Do not worry about resolving PR threads.
5. Review comments:
  - Do not request to split PRs, in review comments. Instead, confirm with user in notes.

### Section `prs-to-author`

1. User will create sections here, minimally headed `[notes]: <branch-name>`.
2. As soon as you see a new section, create branch and worktree, and note the command to open IDE. Do not wait for 'go'.
  - If the header links an existing PR, in any repo, create worktree for the PR's branch, note the command to open IDE, and note the state of the PR (conflicts, failing workflows, comments to address).
3. As soon as something is written to the branch, create a draft PR and add the PR link to the PR section header.
4. User will work to author the PR, either in IDE, or noting the instructions to you. When working through dashboard, commit and push the changes to the PR. When working in IDE, use user preferences.
5. When user will note something like 'prepare for review with X'
  a. Loop through the the steps:
    - carefully review the PR and push the corrections
    - post `gemeni/review`, address all the comments, and resolve all threads
    - make sure all workflows are passing
    - if user decision is needed, note the question
  b. When PR looks good, all comments are addressed, and workflows are green, confirm with user, assign the reviewer X on the PR, draft message to send in chat, and create the section for this PR in `prs-to-merge`.

### Section `prs-to-merge`

1. When there are review comments or workflow failures, address them, commit, push, and reply comments.
2. When user decision is needed, note the question on dashboard.
3. When there is no non-addressed failures and comments, note that the PR is ready for next round of review, or for merge.

### Section `requested-reviews`

Keep up-to-date list of the PRs where my review is requested, and that are not listed in `prs-to-review`.

Format:

```
<author>, <name>: <link-to-pr>
```

### Section `mentions`

Keep up-to-date list of the PRs and issues, where:

1. I am mentioned in a comment less than a month ago and did not reply either by comment or emoji.
2. There is someone's comment on an open issue or PR assigned to me

Format:

```
<link-to-pr>: summary of mention
```

### Section `assigned-for-triage`

Keep up-to-date list of the PRs and issues, assigned to me with label
`status: assigned-for-triage`.

Format:

```
<link-to-pr>: <link to triage bot analysis>
```

### Section `stale-branches`

Keep up-to-date list of my branches on remote, that have no commits in last month.

Format:

```
<link-to-branch>: <date of last commit>, <link-to-pr and its state, or 'no PR'>
```

### Section `branches-to-delete`

User lists here the branches to delete, one per line. Usually user moves the lines from `stale-branches`.

1. Delete each listed branch on remote and locally, and remove its line.
2. If the branch has open PR, do not delete it. Note the question first, because deleting the branch closes the PR.

### Section `to-auto-save`

User lists here repos or repos/branches.

Save changes to remote in these repos without confirming with user. 

## Technical details

### Clones

1. Clone repository to ~/_/<repo-name>/main. 
2. If the user have permissions to create branches on the repo, it should be cloned directly, otherwise use/create a fork.

### Worktrees

1. When working with a PR, create a worktree named '<PR-number>_<branch-name>' in '~/_/<repo-name>/'
2. Delete all worktrees, that are not used for PRs, referenced in the dashboard.

### Branches

1. When creating a branch to new PR, name it '<user>/<short-name-specified-by-user>', and push it to remote immediately.
2. Delete branch as soon as branch on remote is deleted.

### Notes

When an action is required from user, not it in a separate line in format:

```
agent: 
...
!!! action required !!!: <instruction>
```

`!!! action required !!!` should be bold.
