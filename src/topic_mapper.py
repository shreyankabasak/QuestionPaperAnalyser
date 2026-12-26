"""Baseline: match each question to syllabus topics using TF-IDF."""
import sys

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from pdf_reader import read_pdf
from question_extractor import extract_questions
from syllabus_parser import parse_syllabus


def load_topics(path):
    """Return a list of (module, topic) pairs from a syllabus PDF."""
    modules = parse_syllabus("\n".join(read_pdf(path)))
    return [(number, topic) for number, topics in modules for topic in topics]


def match_topics(questions, topics):
    """For each question, return the 3 closest topics with scores."""
    vectorizer = TfidfVectorizer(stop_words="english")
    topic_vectors = vectorizer.fit_transform([topic for _, topic in topics])
    question_vectors = vectorizer.transform([q["text"] for q in questions])
    scores = cosine_similarity(question_vectors, topic_vectors)
    results = []
    for row in scores:
        best = row.argsort()[::-1][:3]
        results.append([(topics[i][0], topics[i][1], float(row[i])) for i in best if row[i] > 0])
    return results


if __name__ == "__main__":
    topics = load_topics(sys.argv[1])
    questions = extract_questions("\n".join(read_pdf(sys.argv[2])))
    for q, matches in zip(questions, match_topics(questions, topics)):
        print(f"\nQ{q['number']}: {q['text'][:70]}")
        if not matches:
            print("   needs review (no matching words)")
        for module, topic, score in matches:
            print(f"   {score:.2f}  Module {module}: {topic}")
