

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from app.matcher import faq_matcher

app = FastAPI(
    title="FAQ Chatbot API",
    description=(
        "A lightweight NLP-powered FAQ matching service. Submit a natural "
        "language question and receive the best-matching answer from the "
        "FAQ knowledge base using TF-IDF + cosine similarity."
    ),
    version="1.0.0",
)

# Allow the Streamlit frontend (or any frontend) to call this API.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ----------------------------------------------------------------------
# Schemas
# ----------------------------------------------------------------------
class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, description="The user's question.")


class ChatResponse(BaseModel):
    answer: str
    matched_question: str | None = None
    category: str | None = None
    confidence: float
    matched: bool


class FAQItem(BaseModel):
    id: int
    category: str
    question: str
    answer: str


# ----------------------------------------------------------------------
# Endpoints
# ----------------------------------------------------------------------
@app.get("/health", tags=["Meta"])
def health_check():
    """Simple liveness check."""
    return {"status": "ok"}


@app.post("/chat", response_model=ChatResponse, tags=["Chatbot"])
def chat(request: ChatRequest):
    """
    Take a free-text user message, find the closest matching FAQ using
    TF-IDF + cosine similarity, and return its answer.
    """
    result = faq_matcher.find_best_match(request.message)
    return ChatResponse(
        answer=result.answer,
        matched_question=result.question or None,
        category=result.category or None,
        confidence=round(result.score, 4),
        matched=result.matched,
    )


@app.get("/faqs", response_model=list[FAQItem], tags=["FAQs"])
def list_faqs(category: str | None = Query(default=None, description="Filter by category")):
    """Return all FAQs, optionally filtered by category."""
    faqs = faq_matcher.faqs
    if category:
        faqs = [f for f in faqs if f["category"].lower() == category.lower()]
        if not faqs:
            raise HTTPException(status_code=404, detail=f"No FAQs found for category '{category}'.")
    return faqs


@app.get("/faqs/categories", response_model=list[str], tags=["FAQs"])
def list_categories():
    """Return all distinct FAQ categories."""
    return faq_matcher.get_categories()