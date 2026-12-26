"""Creates a sheet where the correct module of each question is filled by hand."""
import csv
from pathlib import Path

from pdf_reader import read_pdf
from question_extractor import extract_questions

SHEET = Path("data/answer_key.csv")

if SHEET.exists():
    print("Sheet already exists, so it was not overwritten:", SHEET)
else:
    with SHEET.open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.writer(file)
        writer.writerow(["paper", "number", "correct_module", "question"])
        count = 0
        for pdf in sorted(Path("data").glob("IT333*.pdf")):
            for q in extract_questions("\n".join(read_pdf(pdf))):
                writer.writerow([pdf.stem, q["number"], "", q["text"]])
                count += 1
    print("Sheet created with", count, "questions:", SHEET)
