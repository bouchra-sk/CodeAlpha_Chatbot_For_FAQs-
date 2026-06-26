

import json
from dataclasses import dataclass
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from app.preprocessing import preprocess

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "faqs.json"

# Below this similarity score, we consider the match "not confident"
# and return a fallback response instead.
DEFAULT_THRESHOLD = 0.25


@dataclass
class MatchResult:
    question: str
    answer: str
    category: str
    score: float
    matched: bool


class FAQMatcher:
    """TF-IDF + cosine similarity FAQ matcher."""

    def __init__(self, data_path: Path = DATA_PATH, threshold: float = DEFAULT_THRESHOLD):
        self.threshold = threshold
        self.faqs: list[dict] = self._load_faqs(data_path)

        # Preprocess all FAQ questions once at startup.
        self._processed_questions = [preprocess(f["question"]) for f in self.faqs]

        # Fit a single shared TF-IDF vectorizer over the FAQ corpus.
        self.vectorizer = TfidfVectorizer()
        self._faq_matrix = self.vectorizer.fit_transform(self._processed_questions)

    @staticmethod
    def _load_faqs(data_path: Path) -> list[dict]:
        with open(data_path, "r", encoding="utf-8") as f:
            return json.load(f)

    def get_categories(self) -> list[str]:
        return sorted({f["category"] for f in self.faqs})

    def find_best_match(self, user_query: str) -> MatchResult:
        """
        Compute cosine similarity between the (preprocessed) user query
        and every FAQ question, returning the best match plus its score.
        """
        processed_query = preprocess(user_query)

        # Edge case: query becomes empty after preprocessing (e.g. only
        # stopwords/punctuation were entered).
        if not processed_query.strip():
            return MatchResult(
                question="",
                answer=(
                    "I couldn't understand that. Could you rephrase your "
                    "question with a bit more detail?"
                ),
                category="",
                score=0.0,
                matched=False,
            )

        query_vector = self.vectorizer.transform([processed_query])
        similarities = cosine_similarity(query_vector, self._faq_matrix).flatten()

        best_idx = similarities.argmax()
        best_score = float(similarities[best_idx])

        if best_score < self.threshold:
            return MatchResult(
                question="",
                answer=(
                    "I'm not confident I have an answer for that. "
                    "Try rephrasing, or browse our FAQ categories: "
                    f"{', '.join(self.get_categories())}."
                ),
                category="",
                score=best_score,
                matched=False,
            )

        best_faq = self.faqs[best_idx]
        return MatchResult(
            question=best_faq["question"],
            answer=best_faq["answer"],
            category=best_faq["category"],
            score=best_score,
            matched=True,
        )

    def top_k_matches(self, user_query: str, k: int = 3) -> list[MatchResult]:
        """Return the top-k matches, useful for debugging / 'related questions'."""
        processed_query = preprocess(user_query)
        if not processed_query.strip():
            return []

        query_vector = self.vectorizer.transform([processed_query])
        similarities = cosine_similarity(query_vector, self._faq_matrix).flatten()

        top_indices = similarities.argsort()[::-1][:k]
        results = []
        for idx in top_indices:
            faq = self.faqs[idx]
            score = float(similarities[idx])
            results.append(
                MatchResult(
                    question=faq["question"],
                    answer=faq["answer"],
                    category=faq["category"],
                    score=score,
                    matched=score >= self.threshold,
                )
            )
        return results


# Singleton instance shared across the FastAPI app.
faq_matcher = FAQMatcher()