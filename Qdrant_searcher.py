from qdrant_client import QdrantClient
from transformers import AutoModel, AutoTokenizer
import torch
import logging
import requests

class QdrantSearcher:
    def __init__(self, settings, limit=1):
        self.collection_name = settings["qdrant"]["collection"]
        self.tok = AutoTokenizer.from_pretrained(settings["encoder"]["Tokenizer"], use_fast=False)
        self.model = AutoModel.from_pretrained(settings["encoder"]["Model"])
        self.model.eval()
        self.qdrant_client = QdrantClient("http://localhost:6333")
        self.threshold = settings["qdrant"]["searcher_threshold"]
        self.limit = limit
        logging.basicConfig(level=logging.DEBUG)  # Set up logging
        print("QdrantSearcher initialized:")
        print(f"Collection: {self.collection_name}")

    def encode_text(self, text):
        encoded_inputs = self.tok(text, return_tensors="pt", padding=True, truncation=True, max_length=512)
        with torch.no_grad():
            outputs = self.model(**encoded_inputs)
        embeddings = outputs.last_hidden_state.mean(dim=1).cpu().numpy()
        return embeddings.squeeze().tolist()  # Convert to Python list
    
    def search(self, text: str):
        vector = self.encode_text(text)
        try:
            # Custom request handling to bypass Pydantic response parsing issues
            response = requests.post(
                f"http://localhost:6333/collections/{self.collection_name}/points/search",
                json={
                    "vector": vector,
                    "limit": self.limit,
                    "with_payload": True
                }
            )
            response.raise_for_status()
            search_result = response.json()
            #logging.debug(f"Qdrant Response: {search_result}")
            
            # Extract the payloads from the search results
            payloads = [hit['payload'] for hit in search_result['result']]
            return payloads
        except Exception as e:
            logging.error(f"Error during search: {e}")
            return []

# Example usage:
settings = {
    "qdrant": {
        "collection": "collection_volume2",
        "searcher_threshold": 0.5
    },
    "encoder": {
        "Tokenizer": "KB/bert-base-swedish-cased-ner",
        "Model": "KB/bert-base-swedish-cased-ner"
    }
}
searcher = QdrantSearcher(settings)
results = searcher.search("Exempeltext att söka")
print(results)
