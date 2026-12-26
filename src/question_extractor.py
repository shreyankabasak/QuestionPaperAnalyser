"""Splits the text of a question paper into separate questions."""
import re
import sys

from pdf_reader import read_pdf

# Matches the start of a question: Q1. or Q.1 or Q 1) or 1.
START = re.compile(r"^\s*(?:Q\s*\.?\s*(\d+)\s*(\([a-z]\))?\s*[.):]?|(\d+)\s*[.)])\s+(.*)$", re.IGNORECASE)
# Matches marks written at the end of a line, such as [5] or (5 marks)
MARKS = re.compile(r"[\[(]\s*(\d+)\s*(?:marks?)?\s*[\])]\s*$", re.IGNORECASE)


def extract_questions(text):
    """Return a list of questions with number, text and marks."""
    questions = []
    for line in text.splitlines():
        match = START.match(line)
        if match:
            number = (match.group(1) or match.group(3)) + (match.group(2) or "")
            questions.append({"number": number, "text": match.group(4).strip()})
        elif questions and line.strip():
            questions[-1]["text"] += " " + line.strip()

    for question in questions:
        found = MARKS.search(question["text"])
        question["marks"] = int(found.group(1)) if found else None
        question["text"] = MARKS.sub("", question["text"]).strip()
    return questions


if __name__ == "__main__":
    text = "\n".join(read_pdf(sys.argv[1]))
    questions = extract_questions(text)
    print("Questions found:", len(questions))
    for q in questions:
        print(q["number"], "|", q["text"], "| marks:", q["marks"])

