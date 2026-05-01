import logging

import numpy as np
from sklearn.feature_extraction.text import HashingVectorizer


logger = logging.getLogger(__name__)


class EmbeddingClient:
	def __init__(self):
		self.model = None
		try:
			from sentence_transformers import SentenceTransformer

			self.model = SentenceTransformer("all-MiniLM-L6-v2")
		except Exception:
			logger.exception("SentenceTransformer model unavailable; using local TF-IDF fallback")

	def get_embedding(self, text: str) -> list[float]:
		return self.get_embeddings_batch([text])[0]

	def get_embeddings_batch(self, texts: list[str]) -> list[list[float]]:
		if self.model is not None:
			return self.model.encode(texts).tolist()

		vectorizer = HashingVectorizer(n_features=512, alternate_sign=False, norm="l2")
		matrix = vectorizer.transform(texts)
		return matrix.toarray().tolist()

	def cosine_similarity(self, emb_a: list[float], emb_b: list[float]) -> float:
		a = np.array(emb_a)
		b = np.array(emb_b)
		return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-8))
