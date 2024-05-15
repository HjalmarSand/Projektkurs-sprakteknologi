import torch
import pandas as pd
from qdrant_client import QdrantClient
from qdrant_client.http.models import VectorParams, Distance
from transformers import AutoModel, AutoTokenizer


class QdrantUploader:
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
        JSON = f"data/entries_JSON_volume{volume}.json" if volume != "wikidata" else "data/wikidata_entries.json"

        # Read JSON file directly into DataFrame
        dictionary = pd.read_json(JSON, dtype={"entry_id": str})
        if 'text' not in dictionary.columns:
            raise ValueError("The 'text' column does not exist in the DataFrame")
            
        texts =  dictionary['text'].tolist()
        vectors = self.encode_texts(texts)

        collection_name = "collection_volume" + volume
        vector_params = VectorParams(size=768, distance=Distance.COSINE)

        self.client.recreate_collection(
            collection_name=collection_name,
            vectors_config=vector_params
        )

        # Upload data to Qdrant
        self.client.upload_collection(
            collection_name=collection_name,
            vectors=vectors,
            payload=dictionary.to_dict(orient='records'),
            ids=None,  # Vector ids will be assigned automatically
            batch_size=256  # How many vectors will be uploaded in a single request?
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
            self.client.delete_collection(collection_name=collection_name)
            print(f"Collection '{collection_name}' has been deleted.")
        else:
            print("No collections found.")

if __name__ == "__main__":
    uploader = QdrantUploader()
    upload_status = uploader.upload_collection("4")
    #uploader.delete_collection()
