"""Baseline: find the Bloom level of a question from its action verbs."""
import csv
import re
from pathlib import Path

from pdf_reader import read_pdf
from question_extractor import extract_questions

NAMES = ["", "Remember", "Understand", "Apply", "Analyse", "Evaluate", "Create"]
VERBS = {
    1: ["define", "list", "state", "name", "what is"],
    2: ["explain", "describe", "summarise", "discuss", "illustrate"],
    3: ["solve", "calculate", "compute", "implement", "trace", "write a program", "draw"],
    4: ["compare", "differentiate", "distinguish", "examine", "analyse", "analyze"],
    5: ["justify", "assess", "critique", "evaluate", "recommend"],
    6: ["design", "develop", "construct", "propose", "formulate"],
}


def classify(question):
    """Return (level, verbs found). The highest level wins. Level 0 means unsure."""
    found = {}
    for level, verbs in VERBS.items():
        for verb in verbs:
            if re.search(rf"\b{verb}\b", question, re.IGNORECASE):
                found.setdefault(level, []).append(verb)
    if not found:
        return 0, []
    level = max(found)
    return level, found[level]


if __name__ == "__main__":
    with open("data/dccn_labels.csv", encoding="utf-8-sig") as file:
        labels = {(r["paper"], r["number"]): r["bloom_level"] for r in csv.DictReader(file)}
    correct = total = 0
    for pdf in sorted(Path("data").glob("IT333*.pdf")):
        for q in extract_questions("\n".join(read_pdf(pdf))):
            level, verbs = classify(q["text"])
            truth = labels.get((pdf.stem, q["number"]), "")
            if truth:
                total += 1
                correct += str(level) in truth.split(",")
            print(f"{pdf.stem} Q{q['number']}: {NAMES[level] or 'Needs review'} {verbs} | paper says: {truth or '-'}")
    print(f"\nMatched the paper: {correct} of {total} ({100 * correct / total:.0f}%)")
