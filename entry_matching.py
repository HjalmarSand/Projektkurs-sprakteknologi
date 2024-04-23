#A file that takes two JSON files of real world ecyklopedia entries and compares and finds the best matches using Qdrant
import json
from qdrant_client import QdrantClient
from qdrant_client.http.models import VectorParams,Distance
import numpy as np
from transformers import AutoModel,AutoTokenizer
import torch
import pandas as pd


tok = AutoTokenizer.from_pretrained('KB/bert-base-swedish-cased-ner', use_fast=False)
model = AutoModel.from_pretrained('KB/bert-base-swedish-cased-ner')
model.eval()

def encode_texts(text_list, tokenizer = tok, model = model):
    encoded_inputs = tokenizer(text_list, padding=True, truncation=True, return_tensors="pt", max_length=512)
    with torch.no_grad():
        outputs = model(**encoded_inputs)
    embeddings = outputs.last_hidden_state.mean(dim=1).cpu().numpy()
    return embeddings

JSON_2 = "data/entries_JSON_volume2.json"
JSON_3 = "data/entries_JSON_volume3.json"

dictionary2 = pd.read_json(JSON_2)
texts2 = dictionary2['text'].tolist()  # Converts the 'text' column to a list
embeddings2 = encode_texts(texts2, tok, model)

#dictionary3 = pd.read_json(JSON_3)
#texts3 = dictionary3['text'].tolist()  # Converts the 'text' column to a list
#embeddings3 = encode_texts(texts3, tok, model)

np.save("embeddings2.npy", embeddings2, allow_pickle=False)
#np.save("embeddings3.npy", embeddings3, allow_pickle=False)


RUN_OFFLINE = True
JSON2 = "data/entries_JSON_volume2.json"
#JSON3 = "data/entries_JSON_volume3.json"

#Now starting Qdrant and uploading to it 
if RUN_OFFLINE:
    client = QdrantClient("http://localhost:6333")  
else:
    client = QdrantClient(
    url="https://adc0c735-8d38-4b48-ac92-c4de7cef5943.us-east4-0.gcp.cloud.qdrant.io:6333", 
    api_key="FT2ENWBA1WzuWIUsoPb9TV6ph4XWEzGSUmjPbzgbAoahvOXq0bH5hA",
    )

collection_name = "collection"
vector_params = VectorParams(size=768, distance=Distance.COSINE)

client.recreate_collection(
    collection_name = collection_name,
    vectors_config = vector_params 
)

with open(JSON2, "r") as file:
    entries = json.load(file)
#fd3 = open("./entries_v3.json"x§   )

# payload is now an iterator over startup data
#payload = map(json.loads, fd2)
#payload = map(json.loads, fd3)

# Load all vectors into memory, numpy array works as iterable for itself.
# Other option would be to use Mmap, if you don't want to load all data into RAM
vectors = np.load("./embeddings2.npy")
#vectors = np.load("./embeddings3.npy")

client.upload_collection(
    collection_name=collection_name,
    vectors=vectors,
    payload=entries,
    ids=None,  # Vector ids will be assigned automatically
    batch_size=256,  # How many vectors will be uploaded in a single request?
)

