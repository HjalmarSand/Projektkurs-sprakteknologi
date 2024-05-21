import tensorflow as tf
import pandas as pd
from transformers import AutoTokenizer
from sklearn.model_selection import train_test_split

# Load the data
data = pd.read_csv('paragraphs_with_annotations.csv', header=None, names=['paragraph', 'headword_length'])

# Initialize the tokenizer
tokenizer = AutoTokenizer.from_pretrained("KB/bert-base-swedish-cased")

# Tokenize the text
def tokenize_texts(texts, tokenizer, max_length=50):
    return tokenizer(texts, padding=True, truncation=True, max_length=max_length, return_tensors='tf')

texts = data['paragraph'].tolist()
labels = data['headword_length'].tolist()

tokenized_texts = tokenize_texts(texts, tokenizer, max_length=50)

# Split the data into training and validation sets
train_texts, val_texts, train_labels, val_labels = train_test_split(
    tokenized_texts['input_ids'], labels, test_size=0.2, random_state=42)

train_texts = tf.convert_to_tensor(train_texts)
val_texts = tf.convert_to_tensor(val_texts)
train_labels = tf.convert_to_tensor(train_labels)
val_labels = tf.convert_to_tensor(val_labels)

# Build the model
def build_model(vocab_size, max_length):
    model = tf.keras.models.Sequential()
    model.add(tf.keras.layers.Embedding(vocab_size, 128, input_length=max_length))
    model.add(tf.keras.layers.SpatialDropout1D(0.2))
    model.add(tf.keras.layers.LSTM(100, dropout=0.2, recurrent_dropout=0.2))
    model.add(tf.keras.layers.Dense(1, activation='linear'))  # Regression model
    model.compile(loss='mean_squared_error', optimizer='adam', metrics=['mae'])
    return model

# Define model parameters
vocab_size = tokenizer.vocab_size
max_length = 50  # Adjust based on your data

# Create the model
model = build_model(vocab_size, max_length)
print(model.summary())

# Train the model
history = model.fit(train_texts, train_labels, epochs=10, batch_size=32, validation_data=(val_texts, val_labels))

# Evaluate the model
loss, mae = model.evaluate(val_texts, val_labels)
print(f"Validation Loss: {loss}")
print(f"Validation MAE: {mae}")
