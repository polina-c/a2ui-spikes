"""Lists the @mentions of the user that have no reply and no reaction.

Usage: mentions.py <login> <ISO time a month ago> <cache file>
stdin: one candidate per line, as "<issue or PR url> <updatedAt>".

A candidate with nothing unanswered is cached with its updatedAt and skipped
until updatedAt changes. A candidate with an unanswered mention is queried on
every pass, because a reaction doesn't change updatedAt.
"""
import json
import os
import re
import subprocess
import sys

ME, SINCE, CACHE_PATH = sys.argv[1].lower(), sys.argv[2], sys.argv[3]
MENTION = re.compile(r"(?<![\w-])@" + re.escape(ME) + r"(?![\w-])", re.I)
POST = "url author{login} createdAt body reactionGroups{viewerHasReacted}"
# reactionGroups is a list field, so it adds no cost: one item costs 1 point.
QUERY = """
query($owner:String!,$name:String!,$number:Int!){
  rateLimit{cost remaining}
  repository(owner:$owner,name:$name){
    issueOrPullRequest(number:$number){
      __typename
      ... on Issue { url state %(p)s comments(last:100){nodes{%(p)s}} }
      ... on PullRequest { url state %(p)s comments(last:100){nodes{%(p)s}}
        reviews(last:100){nodes{url author{login} createdAt: submittedAt body reactionGroups{viewerHasReacted}}}
        reviewThreads(last:100){nodes{comments(last:50){nodes{%(p)s}}}} }
    }
  }
}""" % {"p": POST}


def login(post):
    return ((post.get("author") or {}).get("login") or "").lower()


cache = json.load(open(CACHE_PATH)) if os.path.exists(CACHE_PATH) else {}
queried = skipped = cost = 0
remaining = "?"
lines = []
for line in sys.stdin.read().splitlines():
    url, updated = line.split()
    if cache.get(url) == updated:
        skipped += 1
        continue
    owner, name, number = re.match(r"https://github.com/([^/]+)/([^/]+)/(?:pull|issues)/(\d+)", url).groups()
    r = subprocess.run(
        ["gh", "api", "graphql", "-f", "query=" + QUERY, "-F", "owner=" + owner, "-F", "name=" + name,
         "-F", "number=" + number], capture_output=True, text=True)
    if r.returncode != 0:
        # Often the rate limit: keep the last known state and retry on the next pass.
        lines.append("ERROR %s %s" % (url, r.stderr.strip()[:200]))
        continue
    data = json.loads(r.stdout)["data"]
    queried += 1
    cost += data["rateLimit"]["cost"]
    remaining = data["rateLimit"]["remaining"]
    item = data["repository"]["issueOrPullRequest"]
    posts = [item] + item["comments"]["nodes"]
    if item["__typename"] == "PullRequest":
        posts += item["reviews"]["nodes"]
        for thread in item["reviewThreads"]["nodes"]:
            posts += thread["comments"]["nodes"]
    posts = [p for p in posts if p.get("createdAt")]  # a pending review has no time
    last_mine = max((p["createdAt"] for p in posts if login(p) == ME), default="")
    unanswered = [
        p for p in posts
        if login(p) != ME and MENTION.search(p.get("body") or "")
        and p["createdAt"] >= SINCE and p["createdAt"] > last_mine
        and not any(g["viewerHasReacted"] for g in p["reactionGroups"])
    ]
    if unanswered:
        cache.pop(url, None)
    else:
        cache[url] = updated
    for p in sorted(unanswered, key=lambda p: p["createdAt"]):
        lines.append("UNANSWERED %s %s %s %s %s" % (url, item["state"], p["createdAt"], login(p), p["url"]))
        lines.append("    " + " ".join(p["body"].split())[:700])

json.dump(cache, open(CACHE_PATH, "w"), indent=1)
print("queried %d, skipped %d cached, cost %d, GraphQL quota left %s" % (queried, skipped, cost, remaining))
print("\n".join(lines))
