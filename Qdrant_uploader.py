import torch
import pandas as pd
import json
from qdrant_client import QdrantClient
from qdrant_client.http.models import VectorParams, Distance
from transformers import AutoModel, AutoTokenizer

class QdrantUploader:
    def __init__(self, settings):
        self.settings = settings
        self.tokenizer = AutoTokenizer.from_pretrained(settings["encoder"]["Tokenizer"], use_fast=False)
        self.model = AutoModel.from_pretrained(settings["encoder"]["Model"])
        self.model.eval()  # Set the model to evaluation mode
        self.client = QdrantClient("http://localhost:6333")

    def encode_texts(self, text_list, batch_size=32):
        # Process texts in batches to reduce memory usage
        all_embeddings = []
        for i in range(0, len(text_list), batch_size):
            batch_texts = text_list[i:i + batch_size]
            encoded_inputs = self.tokenizer(batch_texts, padding=True, truncation=True, return_tensors="pt", max_length=512)
            with torch.no_grad():
                outputs = self.model(**encoded_inputs)
            embeddings = outputs.last_hidden_state.mean(dim=1).cpu().numpy()
            all_embeddings.extend(embeddings)
            print(f"Encoded {i + len(batch_texts)} out of {len(text_list)}")
        return all_embeddings

    def upload_collection(self):
        JSON = self.settings["qdrant"]["input_data"] 

        # Read JSON file directly into DataFrame
        dictionary = pd.read_json(JSON, dtype={"entry_id": str})

        if 'text' not in dictionary.columns:
            raise ValueError("The 'text' column does not exist in the DataFrame")

        texts = dictionary['text'].tolist()
        batch_size = 32  # Adjust based on your system's capabilities
        # TODO: vectors cant hold all the encodings in size, need to create batches for vectors as well
        vectors = self.encode_texts(texts, batch_size=batch_size)

        collection_name = self.settings["qdrant"]["collection_name"]
        vector_params = VectorParams(size=768, distance=Distance.COSINE)

        self.client.recreate_collection(
            collection_name=collection_name,
            vectors_config=vector_params
        )

        # Upload vectors in batches
        for i in range(0, len(vectors), batch_size):
            batch_vectors = vectors[i:i + batch_size]
            batch_payload = dictionary.iloc[i:i + batch_size].to_dict(orient='records')
            self.client.upload_collection(
                collection_name=collection_name,
                vectors=batch_vectors,
                payload=batch_payload,
                batch_size=batch_size
            )
            print(f"Uploaded {i + len(batch_vectors)} out of {len(vectors)}")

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
    with open('settings.json') as f:
        config = json.load(f)[0]
    uploader = QdrantUploader(config)
    upload_status = uploader.upload_collection()
    #uploader.delete_collection()
