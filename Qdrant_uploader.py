#A file that takes two JSON files of real world ecyklopedia entries and compares and finds the best matches using Qdrant
import json
from qdrant_client import QdrantClient
from qdrant_client.http.models import VectorParams,Distance
import numpy as np
from transformers import AutoModel,AutoTokenizer
import torch
import pandas as pd

#TODO: To save memory, read the JSON file in chunks
class Qdrant_uploader:
    def __init__(self):
        self.tokenizer = AutoTokenizer.from_pretrained('KB/bert-base-swedish-cased-ner', use_fast=False)
        self.model = AutoModel.from_pretrained('KB/bert-base-swedish-cased-ner')
        self.model.eval()  # Set the model to evaluation mode
        self.client = QdrantClient("http://localhost:6333")

    def encode_texts(self, text_list):
        encoded_inputs = self.tokenizer(text_list, padding=True, truncation=True, return_tensors="pt", max_length=512)
        with torch.no_grad():
            outputs = self.model(**encoded_inputs)
        embeddings = outputs.last_hidden_state.mean(dim=1).cpu().numpy()
        return embeddings

    def upload_collection(self, volume: str, run_offline: bool = True):
        if volume == "wikidata":
            JSON = "data/wikidata_entries.json"
        else:
            JSON = "data/entries_JSON_volume" + volume + ".json"

        dictionary2 = pd.read_json(JSON)
        texts2 = dictionary2['text'].tolist()  # Converts the 'text' column to a list
        vectors = self.encode_texts(texts2)

        collection_name = "collection_volume" + volume #If changed, also change in Qdrant_service.py
        vector_params = VectorParams(size=768, distance=Distance.COSINE)

        self.client.recreate_collection(
            collection_name = collection_name,
            vectors_config = vector_params 
        )

        with open(JSON, "r") as file:
            entries = json.load(file)

        self.client.upload_collection(
            collection_name=collection_name,
            vectors=vectors,
            payload=entries,
            ids=None,  # Vector ids will be assigned automatically
            batch_size=256,  # How many vectors will be uploaded in a single request?
        )
        return "Upload complete"

    def delete_collection(self):
        response = self.client.http.collections_api.get_collections()
        collections = response.result.collections
        if collections:
            print("Current collections in Qdrant:")
            for collection in collections:
                print(f"Collection Name: {collection.name}")
            print(" ")    
            print("Which collection would you like to delete?")
            collection_name = input("Enter the collection name: ")
            # Delete the collection
            self.client.delete_collection(collection_name=collection_name)
            print(f"Collection '{collection_name}' has been deleted.")
        else:
            print("No collections found.")



uploader = Qdrant_uploader()
uploader.upload_collection("wikidata")
#uploader.delete_collection()

