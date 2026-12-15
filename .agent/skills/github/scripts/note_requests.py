#!/usr/bin/env python3
"""Prints the Docs API requests that add an agent note after a paragraph of the dashboard.

Usage: note_requests.py <endIndex of the paragraph> <note text> [<action line>...]

The note becomes a new paragraph `agent: <time> <note text>`, with `agent:` in bold. The action
lines, if any, become one more paragraph that starts with a bold `!!! action required !!!`, with
one line per instruction. The new paragraphs are set to normal text: inserted after a PR's
header, which is a heading, they would take the heading's style. Send the output as `requests`,
with the revision ID of the last read. When one edit adds several notes, build the requests from
the bottom of the doc up.
"""
import json
import subprocess
import sys

ACTION = "!!! action required !!!"


def bold(start, end, on):
    return {"updateTextStyle": {"range": {"startIndex": start, "endIndex": end},
                                "textStyle": {"bold": on}, "fields": "bold"}}


def main():
    end = int(sys.argv[1])
    now = subprocess.check_output(["date", "+%b %-d %H:%M"]).decode().strip()
    note = f"agent: {now} {sys.argv[2]}"
    text = "\n" + note
    actions = sys.argv[3:]
    if actions:
        text += f"\n{ACTION}: " + "\u000b".join(actions)
    # The new paragraphs start at `end`, right after the inserted newline.
    stop = end - 1 + len(text.encode("utf-16-le")) // 2
    requests = [
        {"insertText": {"location": {"index": end - 1}, "text": text}},
        {"updateParagraphStyle": {"range": {"startIndex": end, "endIndex": stop},
                                  "paragraphStyle": {"namedStyleType": "NORMAL_TEXT"},
                                  "fields": "namedStyleType"}},
        bold(end, stop, False),
        bold(end, end + len("agent:"), True),
    ]
    if actions:
        start = end + len(note.encode("utf-16-le")) // 2 + 1
        requests.append(bold(start, start + len(ACTION), True))
    print(json.dumps(requests, ensure_ascii=False))


if __name__ == "__main__":
    main()
