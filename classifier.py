import json
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
import sys
if sys.version_info[0] >= 3:
    # Python 3.x
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')


def classifier(volume: str):
    
    # Load CSV file with manually labeled data
    df = pd.read_csv("data/clean_data_classifier.csv", names=["text", "is_location"], encoding='utf-8')

    # Create a TF-IDF vectorizer
    vectorizer = TfidfVectorizer(encoding='utf-8')
    X = vectorizer.fit_transform(df["text"])
    y = df["is_location"]

    # Train a logistic regression classifier
    model = LogisticRegression()
    model.fit(X, y)

    # Load JSON file
    with open(f"data/entries_JSON_volume{volume}.json", 'r', encoding='utf-8') as file:
        original_data = json.load(file)

    # Convert the dictionary of dictionaries to a list of dictionaries
    entries = list(original_data.values())

    # Prepare text data for prediction
    texts = [entry['text'] for entry in entries]

    # Predict and Split JSON Entries
    predictions = model.predict(vectorizer.transform(texts))
    locations = []
    non_locations = []
    print(predictions)
    for entry, pred in zip(entries, predictions):
        if pred == "1":
            locations.append(entry)
        else:
            non_locations.append(entry)

    # Save as JSON Files
    with open('data/locations.json', 'w', encoding='utf-8') as loc_file:

        json.dump(locations, loc_file, indent=4, ensure_ascii=False)

    with open('data/non_locations.json', 'w',encoding='utf-8') as non_loc_file:
        json.dump(non_locations, non_loc_file, indent=4, ensure_ascii=False)

# Call the classifier with the specific volume
classifier("2")
