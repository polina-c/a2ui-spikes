#!/bin/bash
# Prints the end of each failed job's log, without the setup and cleanup noise.
#
# Usage: failed_logs.sh <owner/repo> <lines> "<run-id> <job-id> <name>"...
#   The ids are in the link that `gh pr checks <number>` prints for a failed check:
#   .../actions/runs/<run-id>/job/<job-id>
#
# `gh run view --log-failed` refuses while other jobs of the run are still going. Then the
# job's own log is read through the API, up to the line that reports the failing exit code.
repo=$1; n=$2; shift 2
for pair in "$@"; do
  set -- $pair
  echo "=== $3"
  log=$(gh run view "$1" -R "$repo" --job "$2" --log-failed 2>&1)
  if echo "$log" | grep -q "is still in progress"; then
    log=$(gh api "repos/$repo/actions/jobs/$2/logs" 2>&1 | sed '/Process completed with exit code/q')
  fi
  # perl, because the sed of macOS reads neither \t nor \x1b. `gh run view` prints the escape
  # character as the two characters ^[, and the API returns it as is.
  echo "$log" | perl -pe 's/^[^\t]*\t[^\t]*\t[0-9TZ:.-]+ //; s/^\d{4}-[0-9TZ:.-]+ //; s/(\e|\^\[)\[[0-9;]*[A-Za-z]//g' | grep -v "^\s*$" | grep -v "YN0007\|YN0000\|##\[group\]\|##\[endgroup\]\|Post job\|Cleaning up\|git config\|http\..*extraheader" | tail -"$n" | cut -c1-260
done
