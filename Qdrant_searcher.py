from qdrant_client import QdrantClient
from transformers import AutoModel, AutoTokenizer
import torch
import numpy as np

class QdrantSearcher:
    def __init__(self, settings, limit=1):
        self.collection_name = settings["qdrant"]["collection"]
        self.tok = AutoTokenizer.from_pretrained(settings["encoder"]["Tokenizer"], use_fast=False)
        self.model = AutoModel.from_pretrained(settings["encoder"]["Model"])
        self.model.eval()
        self.qdrant_client = QdrantClient("http://localhost:6333")
        self.threshold = settings["qdrant"]["searcher_threshold"]
        self.limit = limit
    
    def encode_text(self, text):
        encoded_inputs = self.tok(text, return_tensors="pt", padding=True, truncation=True, max_length=512)
        with torch.no_grad():
            outputs = self.model(**encoded_inputs)
        embeddings = outputs.last_hidden_state.mean(dim=1).cpu().numpy()
        return embeddings.squeeze().tolist()  # Convert to Python list
    
    def search(self, text: str):
        vector = self.encode_text(text)  
        search_result = self.qdrant_client.search(
        collection_name=self.collection_name,
        query_vector=vector,    
        limit=self.limit,
        with_payload=True
        )
        return search_result
        # Extract the payloads from the search results
        payloads = [hit.payload for hit in search_result['hits']]  # Ensure correct path to hits and payloads
        return payloads
