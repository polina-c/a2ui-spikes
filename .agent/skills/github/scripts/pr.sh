#!/bin/bash
# State of one PR, and what happened on it since a given time.
#
# Usage: pr.sh <owner/repo> <number> [<ISO time>]     (default: the last 2 days)
repo=$1; n=$2; since=${3:-$(date -v-2d -u +%Y-%m-%dT%H:%M:%SZ)}
gh pr view "$n" -R "$repo" \
  --json state,isDraft,headRefOid,headRefName,author,reviewDecision,mergeable,mergedAt,reviewRequests,statusCheckRollup \
  -q '"#'"$n"' \(.state) draft=\(.isDraft) head=\(.headRefOid[0:9]) \(.headRefName) by \(.author.login) decision=\(.reviewDecision) mergeable=\(.mergeable) merged=\(.mergedAt) requested=\([.reviewRequests[]|(.login // .name)]|join(",")) failing=\([.statusCheckRollup[]|select(.conclusion=="FAILURE" or .state=="FAILURE")|(.name // .context)]|join(",")) pending=\([.statusCheckRollup[]|select(.status!=null and .status!="COMPLETED")|.name]|join(","))"'
gh api "repos/$repo/issues/$n/timeline?per_page=100" --paginate \
  -q '.[]|select((.created_at // .submitted_at // .committer.date // "") >= "'"$since"'")|"  \(.created_at // .submitted_at // .committer.date) \(.event) \(.actor.login // .user.login // .committer.name // "")\(if .assignee then " -> " + .assignee.login else "" end) \((.body // .message // "")[0:200]|gsub("\n";" "))"'
gh api "repos/$repo/pulls/$n/comments?per_page=100" --paginate \
  -q '.[]|select(.created_at >= "'"$since"'")|"  \(.created_at) review-comment \(.user.login) \(.path):\(.line // .original_line) id=\(.id) reply_to=\(.in_reply_to_id // "-") \((.body)[0:200]|gsub("\n";" "))"'
