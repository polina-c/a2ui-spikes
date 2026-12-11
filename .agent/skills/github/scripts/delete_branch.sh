#!/bin/bash
# Deletes branches on the remote and locally, after saving their tips.
#
# Usage: delete_branch.sh [--with-open-prs] <repo-main-dir> <branch>...
#
# --with-open-prs also deletes a branch that has an open PR, which closes the PR.
# Pass it only after the user confirmed that for the branches named.
#
# Prints one line per branch:
#   DELETED    gone on the remote and locally
#   OPEN-PR    skipped: the branch has an open PR, which would close
#   WORKTREE   skipped: a worktree has the local branch checked out
#   NOT-FOUND  no remote or local branch has the name
#   REFUSED    the default branch
#   FAILED     the remote or the local delete failed
#
# Each tip is saved twice: as a line in <git-dir>/deleted-branch-tips.txt, and as a ref
# under refs/deleted/ (remote tip) or refs/deleted-local/ (a local tip that differs),
# which keeps the commits from being pruned. To restore a branch:
#   git push origin refs/deleted/<branch>:refs/heads/<branch>
with_open_prs=no
if [ "$1" = "--with-open-prs" ]; then with_open_prs=yes; shift; fi
MAIN=$1; shift
cd "$MAIN" || exit 1
git fetch -q --prune origin
repo=$(git remote get-url origin | sed -E 's#^.*github\.com[:/]##; s#\.git$##')
default=$(gh repo view "$repo" --json defaultBranchRef -q .defaultBranchRef.name)
tips="$(git rev-parse --git-common-dir)/deleted-branch-tips.txt"
now=$(date '+%Y-%m-%d %H:%M')
for b in "$@"; do
  if [ -z "$default" ] || [ "$b" = "$default" ]; then echo "REFUSED $b"; continue; fi
  remote=$(git rev-parse -q --verify "refs/remotes/origin/$b")
  local=$(git rev-parse -q --verify "refs/heads/$b")
  if [ -z "$remote" ] && [ -z "$local" ]; then echo "NOT-FOUND $b"; continue; fi
  # --head matches the branch name in forks too, so keep only PRs from this repository.
  open=$(gh pr list -R "$repo" --head "$b" --state open --json url,isCrossRepository \
    -q '[.[]|select(.isCrossRepository|not)|.url]|join(" ")')
  if [ -n "$open" ] && [ "$with_open_prs" = no ]; then echo "OPEN-PR $b $open"; continue; fi
  wt=$(git for-each-ref --format='%(worktreepath)' "refs/heads/$b")
  if [ -n "$wt" ]; then echo "WORKTREE $b $wt"; continue; fi
  if [ -n "$remote" ]; then
    echo "$b $remote $now remote" >> "$tips"
    git update-ref "refs/deleted/$b" "$remote"
    # The API call runs no local git hooks, unlike git push --delete.
    if ! gh api -X DELETE "repos/$repo/git/refs/heads/$b" > /dev/null; then echo "FAILED $b remote"; continue; fi
  fi
  if [ -n "$local" ]; then
    if [ "$local" != "$remote" ]; then
      echo "$b $local $now local" >> "$tips"
      git update-ref "refs/deleted-local/$b" "$local"
    fi
    if ! git branch -q -D "$b"; then echo "FAILED $b local"; continue; fi
  fi
  echo "DELETED $b remote=${remote:0:9} local=${local:0:9}${open:+ closed-pr=$open}"
done
git fetch -q --prune origin
