"""Reads the text of a PDF page by page."""
import sys

import pymupdf


def read_pdf(path):
    """Return a list with the text of each page."""
    with pymupdf.open(path) as doc:
        return [page.get_text() for page in doc]


def empty_pages(pages):
    """Return the numbers of pages that have no readable text."""
    return [i for i, text in enumerate(pages, start=1) if not text.strip()]


if __name__ == "__main__":
    pages = read_pdf(sys.argv[1])
    print("Pages:", len(pages))
    print("Pages with no text:", empty_pages(pages))
    sys.stdout.reconfigure(encoding="utf-8")
    print("\n".join(pages)[:1500])
