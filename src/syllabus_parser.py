"""Splits a syllabus into modules and topics."""
import re
import sys

from pdf_reader import read_pdf

MODULE = re.compile(r"(?:Module|Unit)\s*[\u2013\u2014-]?\s*([IVX]+|\d+)\b\s*:?")
END = re.compile(r"TEXT\s*BOOKS?|REFERENCE BOOKS?", re.IGNORECASE)


def parse_syllabus(text):
    """Return a list of (module number, list of topics)."""
    start = text.find("SYLLABUS")
    text = text[start:] if start >= 0 else text
    text = END.split(text)[0]
    parts = MODULE.split(text)
    modules = []
    for number, body in zip(parts[1::2], parts[2::2]):
        body = re.sub(r"(?m)^\s*\d+\s*$", "", body)  # remove lecture hours
        body = " ".join(body.split())
        body = re.sub(r"-\s+(?=[A-Z])", "-", body)  # join words broken at a hyphen
        if ":" in body:  # text before the colon is the module heading
            body = body.split(":", 1)[1]
        # split at , ; or full stop, but not inside brackets or in 802.11
        pieces = re.split(r"(?:[,;]|\.(?!\d))(?![^()]*\))", body)
        topics = [p.strip() for p in pieces if p.strip()]
        modules.append((number, topics))
    return modules


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    for number, topics in parse_syllabus("\n".join(read_pdf(sys.argv[1]))):
        print(f"\nModule {number} ({len(topics)} topics)")
        print(" | ".join(topics))
