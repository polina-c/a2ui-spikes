#!/usr/bin/env python3
"""Prints the Docs API requests that set the short status at the end of PR headers.

Usage: header_status.py <documents.get JSON file> <header startIndex>=<status> ...

A PR header ends with `: <status>`, the status in italics, so that a collapsed PR still shows
what is going on. The italics mark the status: the text after the header's last `: ` is replaced
only when it is italic, so the user's own header text is never touched. A header without a status
gets one, after its trailing spaces are dropped. The status itself must not contain `: `.

Takes several headers at once and orders the requests from the bottom of the doc up. When the
same batch adds notes below a header, put the note requests first: a header edit then shifts
nothing that comes after it. Send the output as `requests`, with the revision ID of that read.
"""
import json
import pathlib
import sys


def body(raw):
    doc = raw.get("content", raw)
    if "tabs" in doc:
        return doc["tabs"][0]["documentTab"]["body"]["content"]
    return doc["body"]["content"]


def size(text):
    return len(text.encode("utf-16-le")) // 2


def requests_for(para, start, status):
    # Each character with its index, without the paragraph's newline.
    chars = []
    for element in para["elements"]:
        run = element.get("textRun")
        if not run:
            continue
        index = element["startIndex"]
        italic = bool(run.get("textStyle", {}).get("italic"))
        for ch in run["content"]:
            if ch != "\n":
                chars.append((index, ch, italic))
            index += size(ch)
    end = chars[-1][0] + size(chars[-1][1]) if chars else start
    text = "".join(ch for _, ch, _ in chars)

    cut = len(chars)
    while cut > 0 and chars[cut - 1][2]:
        cut -= 1
    if cut < len(chars) and text[:cut].endswith(": "):
        cut -= 2  # replace the old `: <status>`
    else:
        # No status yet: drop trailing spaces, and a colon left after the user deleted the status.
        cut = len(text.rstrip().removesuffix(":").rstrip())
    at = chars[cut][0] if cut < len(chars) else end

    inserted = ": " + status
    requests = []
    if at < end:
        requests.append({"deleteContentRange": {"range": {"startIndex": at, "endIndex": end}}})
    requests += [
        {"insertText": {"location": {"index": at}, "text": inserted}},
        # Text typed after a link takes the link's style: clear it.
        {"updateTextStyle": {"range": {"startIndex": at, "endIndex": at + size(inserted)}, "textStyle": {},
                             "fields": "link,foregroundColor,underline,italic"}},
        {"updateTextStyle": {"range": {"startIndex": at + 2, "endIndex": at + size(inserted)},
                             "textStyle": {"italic": True}, "fields": "italic"}},
    ]
    return requests


def main():
    raw = json.loads(pathlib.Path(sys.argv[1]).read_text())
    paragraphs = {item["startIndex"]: item["paragraph"] for item in body(raw) if "paragraph" in item}
    edits = []
    for arg in sys.argv[2:]:
        start, status = arg.split("=", 1)
        if ": " in status:
            sys.exit(f"The status must not contain ': ': {status}")
        if int(start) not in paragraphs:
            sys.exit(f"No paragraph starts at {start}")
        edits.append((int(start), status))
    requests = []
    for start, status in sorted(edits, reverse=True):
        requests += requests_for(paragraphs[start], start, status)
    print(json.dumps(requests, ensure_ascii=False))


if __name__ == "__main__":
    main()
