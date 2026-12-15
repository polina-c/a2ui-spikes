#!/usr/bin/env python3
"""Lists the paragraphs of the dashboard from a saved Docs API `documents.get` reply.

Usage: doc_paragraphs.py <documents.get JSON file> [<state-dir>]

Prints the revision ID, then one line per paragraph: start index, end index, flags and text.
Flags: 2 or 3 = a heading of that level (2 for a section, 3 for a PR in it), H = another heading,
b = the first run is bold, U = a user note that needs its prefix rewritten
(not bold, not lower-case, or without a time).
With <state-dir>, also prints a diff with the paragraphs of the last run, and saves this run.
"""
import difflib
import json
import pathlib
import re
import sys


def find_body(doc):
    doc = doc.get("content", doc)
    if "tabs" in doc:
        return doc["revisionId"], doc["tabs"][0]["documentTab"]["body"]["content"]
    return doc["revisionId"], doc["body"]["content"]


def main():
    raw = json.loads(pathlib.Path(sys.argv[1]).read_text())
    if isinstance(raw, list):  # a saved tool result: a list of text parts
        raw = json.loads(raw[0]["text"])
    revision, content = find_body(raw)
    lines = []
    for item in content:
        para = item.get("paragraph")
        if not para:
            continue
        runs = [e for e in para["elements"] if "textRun" in e]
        text = "".join(e["textRun"]["content"] for e in runs).rstrip("\n").replace("\u000b", "\\v")
        first = runs[0]["textRun"] if runs else {"content": "", "textStyle": {}}
        style = para["paragraphStyle"].get("namedStyleType", "")
        level = style[-1] if style.startswith("HEADING_") else ("H" if style in ("TITLE", "SUBTITLE") else "-")
        bold = bool(first.get("textStyle", {}).get("bold"))
        flags = level + ("b" if bold else "-")
        if re.match(r"\s*user:", text, re.I):
            ok = bold and first["content"].startswith("user:") and re.match(
                r"user: [A-Z][a-z]{2} \d{1,2} \d{2}:\d{2}", text)
            flags += "-" if ok else "U"
        else:
            flags += "-"
        lines.append((item["startIndex"], item["endIndex"], flags, text))

    print(f"revisionId {revision}")
    for start, end, flags, text in lines:
        print(f"{start:6} {end:6} {flags} {text}")

    if len(sys.argv) > 2:
        last = pathlib.Path(sys.argv[2]) / "paragraphs.last.txt"
        now = [text for _, _, _, text in lines]
        if last.exists():
            diff = list(difflib.unified_diff(last.read_text().split("\n"), now, "last", "now", lineterm="", n=0))
            print("== paragraph changes since the last run")
            print("\n".join(diff) if diff else "(none)")
        last.write_text("\n".join(now))


if __name__ == "__main__":
    main()
