import torch
import pandas as pd
import json
import uuid
from qdrant_client import QdrantClient, models
from qdrant_client.http.models import VectorParams, Distance
from transformers import AutoModel, AutoTokenizer

class QdrantUploader:
    def __init__(self, settings):
        self.settings = settings
        self.device = settings["device"]["name"]
        self.tokenizer = AutoTokenizer.from_pretrained(settings["encoder"]["Tokenizer"], use_fast=False)
        self.model = AutoModel.from_pretrained(settings["encoder"]["Model"]).to(self.device)
        self.model.eval()  # Set the model to evaluation mode
        self.client = QdrantClient("http://localhost:6333")

    def encode_text(self, text):
        encoded_inputs = self.tokenizer(text, padding=True, truncation=True, return_tensors="pt", max_length=512).to(self.device)
        with torch.no_grad():
            outputs = self.model(**encoded_inputs)
        embedding = outputs.last_hidden_state.mean(dim=1).cpu().numpy()
        return embedding.squeeze().tolist()  # Ensure it's a list for Qdrant compatibility
    
    def generate_uuid(self, entry_id):
        return str(uuid.uuid5(uuid.NAMESPACE_DNS, entry_id))

    def upload_collection(self):
        JSON = self.settings["qdrant"]["input_data"] 

        # Read JSON file directly into DataFrame
        dictionary = pd.read_json(JSON, dtype={"entry_id": str})

        texts = dictionary['text'].tolist()
        collection_name = self.settings["qdrant"]["collection"]
        vector_params = VectorParams(size=768, distance=Distance.COSINE)

        self.client.recreate_collection(  
            collection_name=collection_name,
            vectors_config=vector_params
        )

        # Upload each vector individually
        for i in range(len(texts)):
            print(f"Uploading {i + 1} out of {len(texts)}")
            text = texts[i]
            vector = self.encode_text(text)
            entry = dictionary.iloc[i].to_dict()
            point = models.PointStruct(
                id=self.generate_uuid(entry['entry_id']),
                vector=vector,
                payload={
                    'entry_id': entry['entry_id'], 
                    'entry': entry['entry'],
                    'text': entry['text'],
                    'qid': entry['qid'],
                    'type': entry['type'],
                    'volume': entry['volume'],
                    'synonyms': entry['synonyms']
                }
            )
       
            self.client.upsert(
                collection_name=collection_name,
                wait=True,
                points=[point]
            )
                    
        return "Upload complete of volume " + entry['volume']
    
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
            self.client.delete_collection(collection_name=collection_name)
            print(f"Collection '{collection_name}' has been deleted.")
        else:
            print("No collections found.")

    

if __name__ == "__main__":
    with open('settings.json') as f:
        config = json.load(f)[0]
    uploader = QdrantUploader(config)
    upload_status = uploader.upload_collection()
    print(upload_status)
    #uploader.delete_collection()
