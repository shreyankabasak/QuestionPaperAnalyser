"""Main method: match questions to syllabus topics using sentence embeddings."""
import sys

from sentence_transformers import SentenceTransformer

from pdf_reader import read_pdf
from question_extractor import extract_questions
from topic_mapper import load_topics


def match_topics(model, questions, topics):
    """For each question, return the 3 closest topics with scores."""
    topic_vectors = model.encode([t for _, t in topics], normalize_embeddings=True)
    question_vectors = model.encode([q["text"] for q in questions], normalize_embeddings=True)
    scores = question_vectors @ topic_vectors.T  # cosine similarity
    results = []
    for row in scores:
        best = row.argsort()[::-1][:3]
        results.append([(topics[i][0], topics[i][1], float(row[i])) for i in best])
    return results


if __name__ == "__main__":
    topics = load_topics(sys.argv[1])
    questions = extract_questions("\n".join(read_pdf(sys.argv[2])))
    model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
    for q, matches in zip(questions, match_topics(model, questions, topics)):
        print(f"\nQ{q['number']}: {q['text'][:70]}")
        for module, topic, score in matches:
            print(f"   {score:.2f}  Module {module}: {topic}")
