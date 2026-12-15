#!/bin/bash
# One pass of the local and GitHub checks for the dashboard skill. Prints a short summary.
#
# Usage: pass.sh <state-dir> <repo-main-dir> [<authored-branch>...]
#   state-dir       a scratch folder that lives as long as the watch; holds the last-read
#                   requirements.md and the mentions cache
#   repo-main-dir   the main clone of the repo the dashboard PRs are in, such as ~/_/a2ui/main
#   authored-branch each branch from the prs-to-author section
STATE=$1; MAIN=$2; shift 2
HERE=$(cd "$(dirname "$0")" && pwd)
REQ="$HERE/../requirements.md"
mkdir -p "$STATE"
ME=$(gh api user -q .login)
MONTH_AGO=$(date -v-1m -u +%Y-%m-%dT%H:%M:%SZ)

echo "== now: $(date '+%b %-d %H:%M')"

echo "== requirements.md changes since the last pass"
if [ -f "$STATE/requirements.last.md" ]; then
  diff "$STATE/requirements.last.md" "$REQ" && echo "(none)"
else
  echo "(first pass: read the whole file)"
fi
cp "$REQ" "$STATE/requirements.last.md"

cd "$MAIN" || exit 1
git fetch --all --prune -q 2>&1 | tail -3

echo "== authored branches: commits ahead of origin/main"
for b in "$@"; do
  echo "$b: $(git rev-list --count "origin/main..origin/$b" 2>&1 | tail -1), head $(git rev-parse --short "origin/$b" 2>/dev/null)"
done

echo "== worktrees (path | branch | modified or untracked files)"
git worktree list --porcelain | awk '/^worktree /{print $2}' | while read -r wt; do
  echo "$wt | $(git -C "$wt" rev-parse --abbrev-ref HEAD) | $(git -C "$wt" status --porcelain | wc -l | tr -d ' ')"
done

echo "== local branches whose remote branch is gone"
git for-each-ref --format='%(refname:short)|%(upstream:track)|%(worktreepath)' refs/heads | grep -F '[gone]'

echo "== requested-reviews"
gh search prs --review-requested=@me --state=open --json title,author,url \
  -q '.[]|"\(.author.login), \(.title): \(.url)"'

echo "== assigned-for-triage"
gh search issues --assignee=@me --label="status: assigned-for-triage" --include-prs --state=open --limit 100 \
  --json url,repository,number -q '.[]|"\(.repository.nameWithOwner) \(.number) \(.url)"' |
while read -r repo n url; do
  analysis=$(gh api "repos/$repo/issues/$n/comments?per_page=100" --paginate \
    -q '.[]|select(.body|startswith("**From triage bot, analysis:**"))|.html_url' | tail -1)
  echo "$url: ${analysis:-no analysis yet}"
done

echo "== mentions"
{
  gh search issues --mentions=@me --include-prs --updated=">=$(date -v-1m +%Y-%m-%d)" --limit 200 \
    --json url,updatedAt -q '.[]|"\(.url) \(.updatedAt) mention"'
  gh search issues --assignee=@me --include-prs --state=open --updated=">=$(date -v-1m +%Y-%m-%d)" --limit 200 \
    --json url,updatedAt -q '.[]|"\(.url) \(.updatedAt) assigned"'
} | python3 "$HERE/mentions.py" "$ME" "$MONTH_AGO" "$STATE/mentions_cache.json"

echo "== stale-branches (branch | last commit | newest PR)"
python3 "$HERE/stale_branches.py" "$(git remote get-url origin | sed -E 's#^.*github\.com[:/]##; s#\.git$##')" "$ME" "$MONTH_AGO"
