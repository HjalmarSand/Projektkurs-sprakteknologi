#A file that takes two JSON files of real world ecyklopedia entries and compares and finds the best matches using Qdrant
import json
from qdrant_client import QdrantClient, models
from qdrant_client.http.models import CollectionConfig,VectorParams,Distance,Batch

from transformers import AutoModel,AutoTokenizer,pipeline
import torch

# Swedish pretrained BERT model
tok = AutoTokenizer.from_pretrained('KB/bert-base-swedish-cased', use_fast=False)
model = AutoModel.from_pretrained('KB/bert-base-swedish-cased')

JSON_2 = "entries_v2.json"
JSON_3 = "entries_v3.json"

RUN_OFFLINE = True

#with open(JSON_2, 'r') as file:
#    dictionary2 = json.load(file)

#with open(JSON_3, 'r') as file:
#    dictionary3 = json.load(file)

# Function to encode texts
def encode_texts(text_list, tokenizer = tok, model = model):
    encoded_inputs = tokenizer(text_list, padding=True, truncation=True, return_tensors="pt", max_length=512)
    with torch.no_grad():
        outputs = model(**encoded_inputs)
    # You might want to take the mean of the last hidden states as your embedding
    embeddings = outputs.last_hidden_state.mean(dim=1).cpu().numpy()
    return embeddings

temp = encode_texts(['Detta är en exempelmening.'])

#print(temp)
#print(temp.shape)

quit()


texts2 = [entry['text'] for entry in dictionary2 if 'text' in entry]
embeddings2 = encode_texts(texts2, tok, model)
texts3 = [entry['text'] for entry in dictionary3 if 'text' in entry]
embeddings3 = encode_texts(texts3, tok, model)

if RUN_OFFLINE:
    client = QdrantClient(host="localhost", port=6333)
else:
    client = QdrantClient(
    url="https://adc0c735-8d38-4b48-ac92-c4de7cef5943.us-east4-0.gcp.cloud.qdrant.io:6333", 
    api_key="FT2ENWBA1WzuWIUsoPb9TV6ph4XWEzGSUmjPbzgbAoahvOXq0bH5hA",
    )


collection_name = "my_new_collection"
vector_params = VectorParams(size=768, distance=Distance.COSINE)
if collection_name not in client.list_collections().collections:
    # Create the collection
    client.recreate_collection(
        collection_name=collection_name,
        vector_params=vector_params
    )
    print(f"Collection '{collection_name}' created successfully.")
else:
    print(f"Collection '{collection_name}' already exists.")

client.upsert(
    collection_name = "my-collection",
    points = Batch(
        ids = list(range(1, len(embeddings2) + 1)),

        payload = [],
        
        vectors = embeddings2.tolist()
    )
)