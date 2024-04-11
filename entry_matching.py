#A file that takes two JSON files of real world ecyklopedia entries and compares and finds the best matches using Qdrant
import json

with open('dictionary1.json', 'r') as file:
    dictionary1 = json.load(file)

with open('dictionary2.json', 'r') as file:
    dictionary2 = json.load(file)


