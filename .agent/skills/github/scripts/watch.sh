#!/usr/bin/env bash
# Polls GitHub with pass.sh and pr.sh every 30 seconds, with no agent involved. After each quiet
# poll it prints one short line, such as `13:25:10 no change`. When what the scripts print changes,
# it prints the change and exits. Run it in the background: the agent is woken only when it exits,
# so quiet polls cost no tokens. It doesn't read the dashboard.
#
# Usage: watch.sh <state-dir> <repo-main-dir> <authored-branches> <owner/repo#n>...
#   state-dir          the watch's state folder. The script keeps its own copy in <state-dir>/watch,
#                      so it never uses up the requirements diff or the mentions cache of the
#                      agent's own pass.
#   authored-branches  comma-separated, as passed to pass.sh one by one.
#   owner/repo#n       each PR on the dashboard, such as a2ui-project/a2ui#4819.
# WATCH_INTERVAL sets the seconds between polls (default 30). WATCH_INTERVAL=0 prints one snapshot
# and exits, to test it. A poll itself takes about 40 seconds with 13 PRs, so polls start about
# every 70 seconds, and use about 2,000 of the 5,000 REST calls GitHub allows an hour.
#
# Left out of the comparison: the clock and quota lines, the worktrees' counts of changed files,
# which move as the user edits, and the pending and mergeable fields, which move while CI runs and
# while GitHub recomputes mergeability. A new head, a failing check, a review, a comment, a merge,
# a new mention or review request, and an edit of requirements.md all count. A change must show in
# two snapshots 20 seconds apart, so a network error in one run doesn't wake the agent.
set -u
STATE=$1; MAIN=$2; IFS=, read -ra BRANCHES <<< "$3"; shift 3
INTERVAL=${WATCH_INTERVAL:-30}
HERE=$(cd "$(dirname "$0")" && pwd)
W="$STATE/watch"
mkdir -p "$W"
for f in requirements.last.md mentions_cache.json; do
  [ -f "$W/$f" ] || [ ! -f "$STATE/$f" ] || cp "$STATE/$f" "$W/$f"
done
# WATCH_SINCE (ISO time) makes the snapshots include events from that time on, so a restarted
# watch can show what arrived while no watch ran. It defaults to the start time.
SINCE=${WATCH_SINCE:-$(date -u +%Y-%m-%dT%H:%M:%SZ)}

snapshot() {
  bash "$HERE/pass.sh" "$W" "$MAIN" "${BRANCHES[@]}" 2>&1 \
    | sed '/^== worktrees/,/^== /{/^== /!d;}' \
    | grep -v -e '^== now:' -e '^queried '
  local pr
  for pr in "$@"; do bash "$HERE/pr.sh" "${pr%#*}" "${pr#*#}" "$SINCE" 2>&1; done \
    | sed -E 's/ mergeable=[^ ]*//; s/ pending=.*$//'
}

base=$(snapshot "$@")
if [ "$INTERVAL" = 0 ]; then echo "$base"; exit 0; fi
echo "$(date +%H:%M:%S) watching"
while sleep "$INTERVAL"; do
  now=$(snapshot "$@")
  if [ "$now" != "$base" ]; then
    sleep 20
    now=$(snapshot "$@")
  fi
  if [ "$now" = "$base" ]; then
    echo "$(date +%H:%M:%S) no change"
    continue
  fi
  echo "== GitHub changed, seen at $(date '+%b %-d %H:%M')"
  diff <(echo "$base") <(echo "$now")
  exit 0
done
