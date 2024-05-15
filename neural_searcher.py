from qdrant_client import QdrantClient
from transformers import AutoModel, AutoTokenizer
import torch
import numpy as np

class NeuralSearcher:
    def __init__(self, collection_name):
        self.collection_name = collection_name
        # Initialize encoder model
        self.tok = AutoTokenizer.from_pretrained('KB/bert-base-swedish-cased-ner', use_fast=False)
        self.model = AutoModel.from_pretrained('KB/bert-base-swedish-cased-ner')
        self.model.eval()  # Set the model to evaluation mode
        # Initialize Qdrant client
        self.qdrant_client = QdrantClient("http://localhost:6333")
    
    def encode_text(self, text):
        # Note the change here to handle single text input
        encoded_inputs = self.tok(text, return_tensors="pt", padding=True, truncation=True, max_length=512)
        with torch.no_grad():
            outputs = self.model(**encoded_inputs)
        embeddings = outputs.last_hidden_state.mean(dim=1)  # Mean pooling
        return embeddings.squeeze().tolist()  # Convert to Python list
    
    def search(self, text: str, score_threshold=0.8): #If score_threshold is 0, it will return all results
        # Convert text query into vector
        vector = self.encode_text(text)  # Assuming the function now handles single text input

        search_result = self.qdrant_client.search(
        collection_name=self.collection_name,
        query_vector=vector,    
        top=1,
        distance = 'cosine'  # Get the top 5 closest results
        )
        # Use `vector` to search for the closest vectors in the collection
        
        print("Search result:", search_result)
        return search_result
        # Extract the payloads from the search results
        payloads = [hit.payload for hit in search_result['hits']]  # Ensure correct path to hits and payloads
        return payloads
