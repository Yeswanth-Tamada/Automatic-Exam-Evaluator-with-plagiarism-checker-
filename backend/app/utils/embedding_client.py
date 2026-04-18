import numpy as np
from sentence_transformers import SentenceTransformer


class EmbeddingClient:
	def __init__(self):
		self.model = SentenceTransformer("all-MiniLM-L6-v2")

	def get_embedding(self, text: str) -> list[float]:
		return self.model.encode(text).tolist()

	def get_embeddings_batch(self, texts: list[str]) -> list[list[float]]:
		return self.model.encode(texts).tolist()

	def cosine_similarity(self, emb_a: list[float], emb_b: list[float]) -> float:
		a = np.array(emb_a)
		b = np.array(emb_b)
		return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-8))
