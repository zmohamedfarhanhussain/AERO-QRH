import numpy as np
from mistralai.client import Mistral
from config import Config
from qrh_database import QRH_PROCEDURES


def procedure_to_text(code: str, proc: dict) -> str:
    """Short, symptom-focused text so shared checklist words don't blur scores."""
    return (
        f"Emergency: {proc['title']}\n"
        f"Symptoms: {proc['condition']}\n"
        f"Cause: {proc['accident_context']['failure_mode']}"
    )


def cosine_similarity(vec_a: np.ndarray, vec_b: np.ndarray) -> float:
    """Score how similar two meaning-arrows are (closer to 1 = closer match)."""
    denom = np.linalg.norm(vec_a) * np.linalg.norm(vec_b)
    if denom == 0:
        return 0.0
    return float(np.dot(vec_a, vec_b) / denom)


class QRHRetriever:
    """The Librarian: finds the closest QRH pages by meaning, not exact words."""

    def __init__(self, embed_model: str = "mistral-embed"):
        self.embed_model = embed_model
        self.client = Mistral(api_key=Config.MISTRAL_API_KEY) if Config.MISTRAL_API_KEY else None
        self.codes = []
        self.pages = []
        self.vectors = []

    def _embed(self, texts: list[str]) -> list[np.ndarray]:
        """Ask Mistral's embedding model to convert text into number lists."""
        response = self.client.embeddings.create(
            model=self.embed_model,
            inputs=texts,
        )
        return [np.array(item.embedding, dtype=np.float32) for item in response.data]

    def build_index(self):
        """Read all 7 QRH procedures once and store their meaning-numbers."""
        self.codes = list(QRH_PROCEDURES.keys())
        self.pages = [
            procedure_to_text(code, QRH_PROCEDURES[code])
            for code in self.codes
        ]
        self.vectors = self._embed(self.pages)

    def search(self, query: str, top_k: int = 2) -> list[dict]:
        """Find the top_k closest QRH procedures for what the pilot said."""
        if not self.vectors:
            self.build_index()

        query_vec = self._embed([query])[0]
        scored = []
        for code, page, vec in zip(self.codes, self.pages, self.vectors):
            score = cosine_similarity(query_vec, vec)
            scored.append({
                "code": code,
                "title": QRH_PROCEDURES[code]["title"],
                "score": round(score, 3),
                "page_text": page,
            })

        scored.sort(key=lambda item: item["score"], reverse=True)
        return scored[:top_k]


if __name__ == "__main__":
    retriever = QRHRetriever()
    tests = [
        "nose keeps diving by itself and the wheel is spinning",
        "cabin got foggy and ears popped after a loud pop",
        "weird chemical burning smell near the cockpit screens",
        "airspeed numbers jump everywhere and contradict each other",
        "huge sudden downdraft pushing us toward the runway",
    ]
    for q in tests:
        top = retriever.search(q, top_k=2)
        print(f"\nPilot: {q}")
        for hit in top:
            print(f"  -> {hit['score']:.3f} | {hit['title']}")
