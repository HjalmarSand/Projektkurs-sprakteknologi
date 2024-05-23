from sklearn.metrics.pairwise import cosine_similarity
import numpy as np
from transformers import AutoModel, AutoTokenizer
import torch

model = AutoModel.from_pretrained('KB/bert-base-swedish-cased-ner')
tokenizer = AutoTokenizer.from_pretrained('KB/bert-base-swedish-cased-ner')

# Example function to encode text using a model (assuming model and tokenizer are initialized)
def encode_text(text, model, tokenizer):
    encoded_inputs = tokenizer(text, return_tensors="pt", padding=True, truncation=True, max_length=512)
    with torch.no_grad():
        outputs = model(**encoded_inputs)
    embeddings = outputs.last_hidden_state.mean(dim=1)
    return embeddings.squeeze().numpy()

# Example usage:
text1 = "Aachen,   stad i Rhenlandet nära gränsen till Holland och Belgien; 111, 000 inv. A. är beläget i den lilla floden Wurms dalgång och omgives av skogklädda kullar. Stadens märkligaste byggnad är domkyrka"
text2 = "Aachen  Rhenprovinsen, 4, 155 kvkm. med 614, 964 inv. (1900). (Lat. Aquisgranum , fr. Aix-la-Chapelle ) Hufvudort i nyssnämnda område, vid den lilla ån Worm l. Wurm, nära gränsen till Holland och Belgien"

embedding1 = encode_text(text1, model, tokenizer)
embedding2 = encode_text(text2, model, tokenizer)

# Calculate cosine similarity
similarity = cosine_similarity([embedding1], [embedding2])[0][0]
print("Cosine Similarity:", similarity)