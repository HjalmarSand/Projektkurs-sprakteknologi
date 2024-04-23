import json
from qdrant_client import QdrantClient, models
from qdrant_client.http.models import CollectionConfig,VectorParams,Distance,Batch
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
JSON_3 = "entries_v3.json"

dictionary2 = pd.read_json(JSON_2)
texts2 = dictionary2['text'].tolist()  # Converts the 'text' column to a list
embeddings2 = encode_texts(texts2, tok, model)
print(embeddings2.shape)

#dictionary3 = pd.read_json("./startups_demo.json", lines=True)
#texts3 = [entry['text'] for entry in dictionary3 if 'text' in entry]
#embeddings3 = encode_texts(texts3, tok, model)

np.save("embeddings2.npy", embeddings2, allow_pickle=False)
#np.save("embeddings3.npy", embeddings3, allow_pickle=False)
