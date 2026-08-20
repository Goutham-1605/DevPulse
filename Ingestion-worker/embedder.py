import os
from sentence_transformers import SentenceTransformer

MODEL_NAME = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")

# Loaded once when the worker starts — this downloads the model on first run
# (a few hundred MB) and then runs fully offline after that.
_model = SentenceTransformer(MODEL_NAME)


def embed_event(event: dict) -> list:
    """
    Turn an event into a vector. We embed the message plus a couple of
    metadata fields so semantically similar events (even with different
    exact wording) end up close together in vector space.
    """
    text_parts = [event["service"], event["event_type"], event["message"]]
    metadata = event.get("metadata", {})
    if metadata:
        text_parts.append(" ".join(f"{k}:{v}" for k, v in metadata.items()))

    text = " | ".join(text_parts)
    vector = _model.encode(text, normalize_embeddings=True)
    return vector.tolist()