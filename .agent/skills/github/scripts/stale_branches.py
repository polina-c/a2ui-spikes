"""Lists the user's branches on the remote that have no commits since a given time.

Usage: stale_branches.py <owner/repo> <login> <ISO time a month ago>

A branch is the user's when the user created it (the repository activity log)
or wrote its last commit. Prints one line per stale branch, oldest first:
<branch> | <date of last commit> | <newest PR url> <its state>, or "no PR".
"""
import datetime
import json
import subprocess
import sys

REPO, ME, SINCE = sys.argv[1], sys.argv[2].lower(), sys.argv[3]
OWNER, NAME = REPO.split("/")
QUERY = """
query($owner:String!,$name:String!,$cursor:String){
  repository(owner:$owner,name:$name){
    refs(refPrefix:"refs/heads/", first:100, after:$cursor){
      pageInfo{hasNextPage endCursor}
      nodes{ name target{ ... on Commit { committedDate author{user{login}} } }
        associatedPullRequests(first:1, orderBy:{field:UPDATED_AT,direction:DESC}){ nodes{ url state } } }
    }
  }
}"""


def gh(*args):
    return subprocess.run(["gh", "api"] + list(args), capture_output=True, text=True, check=True).stdout


created = set(
    ref[len("refs/heads/"):]
    for ref in gh("repos/%s/activity?actor=%s&activity_type=branch_creation&per_page=100" % (REPO, ME),
                  "--paginate", "-q", ".[].ref").split())

branches, cursor = [], None
while True:
    args = ["graphql", "-f", "query=" + QUERY, "-F", "owner=" + OWNER, "-F", "name=" + NAME]
    if cursor:
        args += ["-f", "cursor=" + cursor]
    refs = json.loads(gh(*args))["data"]["repository"]["refs"]
    branches += refs["nodes"]
    if not refs["pageInfo"]["hasNextPage"]:
        break
    cursor = refs["pageInfo"]["endCursor"]

stale = []
for b in branches:
    commit = b["target"]
    author = (((commit.get("author") or {}).get("user") or {}).get("login") or "").lower()
    if (b["name"] in created or author == ME) and commit["committedDate"] < SINCE:
        stale.append((commit["committedDate"], b))
for committed, b in sorted(stale, key=lambda s: s[0]):
    day = datetime.datetime.strptime(committed[:10], "%Y-%m-%d")
    prs = b["associatedPullRequests"]["nodes"]
    pr = "%s %s" % (prs[0]["url"], prs[0]["state"].lower()) if prs else "no PR"
    print("%s | %s %d | %s" % (b["name"], day.strftime("%b"), day.day, pr))
