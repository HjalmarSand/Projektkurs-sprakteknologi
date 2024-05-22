import json
import csv
import random


def annotate_entries(json_file_path, csv_file_path):
    # Load the JSON data
    with open(json_file_path, 'r', encoding='utf-8') as file:
        entries = json.load(file)

    random.shuffle(entries)

    
    # Open the CSV file for writing
    with open(csv_file_path, 'a', newline='', encoding='utf-8') as csvfile:
        fieldnames = ['text', 'is_loc']
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        
        # Iterate over each entry in the JSON file
        for entry in entries:
            text = entry['text']
            print(f"Text: {text}\n")
            while True:
                try:
                    # Prompt for annotation
                    is_loc = input("Is this a location? (2 for yes, 1 for no, skip for skip ")
                    if is_loc in ['1', '2']:
                        is_loc = int(is_loc) - 1 # Convert to 0 or 1, faster ergonomically to take 1 and 2 than 1 and 0
                        break
                    elif is_loc == "skip":
                        print("Skipping entry.")
                        text = None
                        is_loc = None
                        break
                except ValueError:
                    print("Invalid input. Please enter 1 or 2.")
            
            # Write the annotated data to the CSV file
            writer.writerow({'text': text, 'is_loc': is_loc})
    
    print(f"Annotated data has been saved to {csv_file_path}")

json_file_path = 'data/entries_JSON_volume2.json'
csv_file_path = 'csv/annotated_data_vol2_classifier.csv'
annotate_entries(json_file_path, csv_file_path)
