import tensorflow as tf
import pandas as pd
#from tensorflow.python.keras.models import Sequential
#from tensorflow.python.keras import layers
from transformers import AutoTokenizer




# Verify versions
print("TensorFlow version:", tf.__version__)
print("Keras version:", tf.keras.__version__)

# Model parameters
vocab_size = 20000  # Adjust based on your vocabulary size
max_length = 50  # Adjust based on your data

tokenizer = AutoTokenizer.from_pretrained("KB/bert-base-swedish-cased")

text = ["Det här är ett exempel på mening.", "Det här är en annan mening."]
encoded_input = tokenizer(text, return_tensors='tf', padding='max_length', max_length=50)
print(encoded_input)

# Build the model
def build_model(vocab_size, max_length):
    model = tf.keras.models.Sequential()
    model.add(tf.keras.layers.Embedding(vocab_size, 128, input_length=max_length))
    model.add(tf.keras.layers.SpatialDropout1D(0.2))
    model.add(tf.keras.layers.LSTM(100, dropout=0.2, recurrent_dropout=0.2))
    model.add(tf.keras.layers.Dense(1, activation='linear'))  # Assuming a regression model
    model.compile(loss='mean_squared_error', optimizer='adam')
    return model

# Create the model
model = build_model(vocab_size, max_length)
print(model.summary())
