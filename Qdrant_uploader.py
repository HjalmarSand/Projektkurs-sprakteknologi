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
        self.tokenizer = AutoTokenizer.from_pretrained(settings["encoder"]["Tokenizer"], use_fast=False)
        self.model = AutoModel.from_pretrained(settings["encoder"]["Model"])
        self.model.eval()  # Set the model to evaluation mode
        self.client = QdrantClient("http://localhost:6333")

    def encode_texts(self, text_list):
        encoded_inputs = self.tokenizer(text_list, padding=True, truncation=True, return_tensors="pt", max_length=512)
        with torch.no_grad():
            outputs = self.model(**encoded_inputs)
        embeddings = outputs.last_hidden_state.mean(dim=1).cpu().numpy()
        return embeddings
    
    def generate_uuid(self, entry_id):
        return str(uuid.uuid5(uuid.NAMESPACE_DNS, entry_id))

    def upload_collection(self):
        JSON = self.settings["qdrant"]["input_data"] 

        # Read JSON file directly into DataFrame
        dictionary = pd.read_json(JSON, dtype={"entry_id": str})

        if 'text' not in dictionary.columns:
            raise ValueError("The 'text' column does not exist in the JSON file. Please check the file and try again.")

        texts = dictionary['text'].tolist()
        batch_size = 128 # Adjust based on your system's capabilities
        # TODO: vectors cant hold all the encodings in size, need to create batches for vectors as well
        collection_name = self.settings["qdrant"]["collection"]
        vector_params = VectorParams(size=768, distance=Distance.COSINE)

        self.client.recreate_collection(  
            collection_name=collection_name,
            vectors_config=vector_params,
            optimizers_config=models.OptimizersConfigDiff( #Set indexing threshhold to 0 for faster and more efficient initial indexing
            indexing_threshold=0,
            )
        )

        # Upload vectors in batches
        for i in range(0, len(texts), batch_size):
            print(f"Uploading {i + batch_size} out of " + str(len(texts)))
            vectors = self.encode_texts(texts[i:i + batch_size])
            batch_payload = dictionary.iloc[i:i + batch_size].to_dict(orient='records')
            points = [
                models.PointStruct(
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
                for entry, vector in zip(batch_payload, vectors)
            ]

            self.client.upsert(
                collection_name=collection_name,
                wait=True,
                points=points
            )
                    
                # Re-enable indexing after data upload
        self.client.update_collection(
            collection_name=collection_name,
            optimizers_config=models.OptimizersConfigDiff(
                indexing_threshold=115161,  # or any other desired value
            ),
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
    with open('settings.json') as f:
        config = json.load(f)[0]
    uploader = QdrantUploader(config)
    upload_status = uploader.upload_collection()
    #uploader.delete_collection()
