import json
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report
from imblearn.over_sampling import SMOTE
from sklearn.model_selection import train_test_split
import nltk
from nltk.corpus import stopwords

nltk.download('stopwords')
swedish_stopwords = stopwords.words('swedish')

# Currently working, Precision of one on the current 
def classifier():

    with open("settings.json", 'r', encoding='utf-8') as file:
        settings = json.load(file)[0]
    
    # Load CSV file with manually labeled data
    df = pd.read_csv(settings["classifier"]["csv_file_path"], names=["text", "is_location"], header=0, encoding='utf-8')
    
    # Print the distribution of labels
    print("Label distribution in training data:")
    print(df['is_location'].value_counts())

    df_train, df_validation = train_test_split(df, test_size=0.2, random_state=42, stratify=df['is_location'])


    vectorizer = TfidfVectorizer(encoding='utf-8', stop_words=swedish_stopwords) #Using swedish stopwords seems to slightly improve precision at the cost of recall
    X_train = vectorizer.fit_transform(df_train["text"])
    y_train = df_train["is_location"]

    smote = SMOTE(random_state=42)
    X_train_resampled, y_train_resampled = smote.fit_resample(X_train, y_train)


    model = LogisticRegression(class_weight='balanced')
    model.fit(X_train_resampled, y_train_resampled)

    with open(settings["classifier"]["volume"], 'r', encoding='utf-8') as file:
        original_data = json.load(file)

    # Directly iterate over the list of dictionaries
    entries = original_data

    texts = [entry['text'] for entry in entries]

    # Predict and Split JSON Entries
    predictions = model.predict(vectorizer.transform(texts))
    locations = []
    non_locations = []
    print("Predictions:", predictions)
    
    for entry, pred in zip(entries, predictions):
        if pred == 1:  # Ensure this matches the type in your labels (int vs string)
            locations.append(entry)
        else:
            non_locations.append(entry)

    # Evaluate the model
    X_validation = vectorizer.transform(df_validation["text"])
    y_validation = df_validation["is_location"]
    validation_predictions = model.predict(X_validation)
    validation_score = model.score(X_validation, y_validation)
    print(f"Validation Score (Accuracy): {validation_score}")
    
    # Detailed classification report
    print("Classification Report:")
    print(classification_report(y_validation, validation_predictions))

    # Save as JSON Files
    with open('data/locations_vol2.json', 'w', encoding='utf-8') as loc_file:
        json.dump(locations, loc_file, indent=4, ensure_ascii=False)

    with open('data/non_locations_vol2.json', 'w', encoding='utf-8') as non_loc_file:
        json.dump(non_locations, non_loc_file, indent=4, ensure_ascii=False)

# Call the classifier with the specific volume
if __name__ == "__main__":
    classifier()
