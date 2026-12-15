#!/usr/bin/env python3
"""Prints the Docs API requests that start a PR section of the dashboard.

Usage: section_requests.py <startIndex of the header> <endIndex of the header> <worktree path> <note text>

Makes the header a heading 3, so the section can be collapsed, and adds two normal paragraphs
after it: `code <worktree path>` in Courier New, and the note `agent: <time> <note text>` with
`agent:` in bold. Send the output as `requests`, with the revision ID of the last read.
"""
import json
import subprocess
import sys


def size(text):
    return len(text.encode("utf-16-le")) // 2


def main():
    start, end, path, note = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3], sys.argv[4]
    now = subprocess.check_output(["date", "+%b %-d %H:%M"]).decode().strip()
    code = f"code {path}"
    note = f"agent: {now} {note}"
    code_start = end
    note_start = code_start + size(code) + 1
    stop = note_start + size(note)
    requests = [
        {"updateParagraphStyle": {"range": {"startIndex": start, "endIndex": end},
                                  "paragraphStyle": {"namedStyleType": "HEADING_3"},
                                  "fields": "namedStyleType"}},
        {"insertText": {"location": {"index": end - 1}, "text": f"\n{code}\n{note}"}},
        {"updateParagraphStyle": {"range": {"startIndex": code_start, "endIndex": stop},
                                  "paragraphStyle": {"namedStyleType": "NORMAL_TEXT"},
                                  "fields": "namedStyleType"}},
        {"updateTextStyle": {"range": {"startIndex": code_start, "endIndex": stop}, "textStyle": {},
                             "fields": "bold,link,foregroundColor,underline,weightedFontFamily"}},
        {"updateTextStyle": {"range": {"startIndex": code_start, "endIndex": code_start + size(code)},
                             "textStyle": {"weightedFontFamily": {"fontFamily": "Courier New", "weight": 400}},
                             "fields": "weightedFontFamily"}},
        {"updateTextStyle": {"range": {"startIndex": note_start, "endIndex": note_start + len("agent:")},
                             "textStyle": {"bold": True}, "fields": "bold"}},
    ]
    print(json.dumps(requests, ensure_ascii=False))


if __name__ == "__main__":
    main()
