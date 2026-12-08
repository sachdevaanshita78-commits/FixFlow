
import os
import json
import numpy as np
from gradio_client import Client


class EmbeddingService:

    def __init__(self):
        self.space_id = "AnshitaSachdeva/fixflow-bge-m3"
        self.model_name = "BAAI/bge-m3"
        self.client = None

    def get_client(self):
        if self.client is None:
            self.client = Client(self.space_id)
        return self.client

    def generate_embeddings(self, texts):

        api_key = os.getenv("BGE_API_KEY")

        if not api_key:
            raise ValueError("BGE_API_KEY is not configured.")

        if isinstance(texts, str):
            texts = [texts]

        if not texts:
            raise ValueError("At least one text is required.")

        # The Hugging Face Space accepts one text per line.
        input_text = "\n".join(str(text) for text in texts)

        result = self.get_client().predict(
            texts=input_text,
            api_key=api_key,
            api_name="/embed"
        )

        # Handle JSON returned as a string, if necessary.
        if isinstance(result, str):
            result = json.loads(result)

        if not isinstance(result, dict):
            raise RuntimeError("Unexpected response from BGE-M3 API.")

        if result.get("dimensions") != 1024:
            raise RuntimeError("BGE-M3 returned an unexpected embedding dimension.")

        embeddings = np.asarray(
            result["embeddings"],
            dtype=np.float32
        )

        if embeddings.shape != (len(texts), 1024):
            raise RuntimeError(
                f"Unexpected embedding shape: {embeddings.shape}"
            )

        return embeddings


embedding_service = EmbeddingService()
