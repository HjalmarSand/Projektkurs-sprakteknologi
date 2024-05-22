import json
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report
from imblearn.over_sampling import SMOTE
from sklearn.model_selection import train_test_split
import nltk
from nltk.corpus import stopwords
import torch
from transformers import AutoTokenizer, AutoModel

# nltk.download('stopwords')
swedish_stopwords = stopwords.words('swedish')

def encode_texts(texts, tokenizer, model):
    """Encode the texts using the BERT model and return the embeddings."""
    encoded_inputs = tokenizer(texts, padding=True, truncation=True, return_tensors="pt", max_length=512)
    with torch.no_grad():
        outputs = model(**encoded_inputs)
    embeddings = outputs.last_hidden_state.mean(dim=1).numpy()
    return embeddings

def classifier():
    with open("settings.json", 'r', encoding='utf-8') as file:
        settings = json.load(file)[0]
    
    df = pd.read_csv(settings["classifier"]["csv_file_path"], names=["text", "is_location"], header=0, encoding='utf-8')
    
    print("Label distribution in training data:")
    print(df['is_location'].value_counts())

    df_train, df_validation = train_test_split(df, test_size=0.2, random_state=42, stratify=df['is_location'])

    tokenizer = AutoTokenizer.from_pretrained('KB/bert-base-swedish-cased-ner')
    model = AutoModel.from_pretrained('KB/bert-base-swedish-cased-ner')

    # Encode training texts
    X_train = encode_texts(df_train["text"].tolist(), tokenizer, model)
    y_train = df_train["is_location"]

    # Apply SMOTE
    smote = SMOTE(random_state=42)
    X_train_resampled, y_train_resampled = smote.fit_resample(X_train, y_train)

    # Train the logistic regression model
    classifier = LogisticRegression(class_weight='balanced', max_iter=1000)
    classifier.fit(X_train_resampled, y_train_resampled)

    # Encode validation texts
    X_validation = encode_texts(df_validation["text"].tolist(), tokenizer, model)
    y_validation = df_validation["is_location"]

    # Get prediction probabilities
    y_probs = classifier.predict_proba(X_validation)[:, 1]
    
    # Adjust the threshold
    threshold = 0.4  # Adjust this value to see how it affects recall
    y_pred_threshold = (y_probs >= threshold).astype(int)
    
    validation_score = classifier.score(X_validation, y_validation)
    print(f"Validation Score (Accuracy): {validation_score}")
    
    print("Classification Report with Adjusted Threshold:")
    print(classification_report(y_validation, y_pred_threshold))

    with open(settings["classifier"]["volume"], 'r', encoding='utf-8') as file:
        entries = json.load(file)

    print("Original data length:", len(entries))
    batch_size = 512
    locations = []
    non_locations = []
    # Iterate through the entries in batches
    for i in range(0, len(entries), batch_size):
        batch_entries = entries[i:i + batch_size]
        batch_texts = [entry['text'] for entry in batch_entries]

        # Encode the batch of texts
        X_batch = encode_texts(batch_texts, tokenizer, model)
        
        # Predict the batch
        predictions = classifier.predict(X_batch)
        
        # Separate entries based on prediction
        for j, entry in enumerate(batch_entries):
            if predictions[j] == 1:
                locations.append(entry)
            else:
                non_locations.append(entry)
        
        # Print progress
        print(f"{i + len(batch_entries)}/{len(entries)}")


    #texts = [entry['text'] for entry in entries]

    # Encode texts for prediction
    #X_entries = encode_texts(texts, tokenizer, model)
    #predictions = classifier.predict(X_entries)

    #print("Predictions:", predictions)
    
    #for entry, pred in zip(entries, predictions):
    #    if pred == 1:
    #        locations.append(entry)
    #    else:
    #        non_locations.append(entry)

    with open(settings["classifier"]["output_path_locations"], 'w', encoding='utf-8') as loc_file:
        json.dump(locations, loc_file, indent=4, ensure_ascii=False)

    with open(settings["classifier"]["output_path_non_locations"], 'w', encoding='utf-8') as non_loc_file:
        json.dump(non_locations, non_loc_file, indent=4, ensure_ascii=False)

if __name__ == "__main__":
    classifier()
