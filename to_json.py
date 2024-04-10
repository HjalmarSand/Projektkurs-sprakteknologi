#Takes a scraped and parsed HTML text and converts it to a JSON entry consisting of an entryid, Entryword, the corresponding text and its QID
import json

entries = []
#TODO add logic for entryid, it should contain the volume, and entry nbr, example: volumenbr_entrynbr_revision -> v1_100_0
with open('html.txt', 'r') as file:
    for line in file:
        if line.startswith('entry:'):

            words = line.split()
            if len(words) > 1:
                entry_name = words[1]  # The first word after 'entry:'

                # Takes the first the first 200 characters including entryword or all characters if less
                text = line[6:206] if len(line) > 206 else line[6:]

                # Create a dictionary for the current entry
                entry_dict = {"entryid": 0, "entryword": entry_name, "text": text.strip(), "type": 0}

                # Add the dictionary to the list 
                entries.append(entry_dict)

with open('output.json', 'w') as json_file:
    json.dump(entries, json_file, indent=4)
