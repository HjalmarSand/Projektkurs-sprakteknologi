#Takes a scraped and parsed HTML text and converts it to a JSON entry consisting of an entryid, Entryword, the corresponding text and its QID
import json

entries = []
EDITION = "v2" #Is either v2 (Uggleupplagan) or v3 (Fjärde upplagan)
TEXT_FROM = "html_" + EDITION +  ".txt"
TEXT_TO = "entries_" + EDITION + ".json"


#TODO add logic for entryid, it should contain the volume, and entry nbr, example: volumenbr_entrynbr_revision -> v1_100_0
with open(TEXT_FROM, 'r') as file:
    for line in file:
        if line.startswith('entry:'):
            words = line.split()
            if len(words) > 1:
                entry_name = words[1]  # The first word after 'entry:'

                # Takes the first the first 200 characters including entryword or all characters if less
                text = line[6:206] if len(line) > 206 else line[6:]

                #TODO add so that entryid also contains the page nbr and entry nbr on the encyklopedia
                entryíd = EDITION 

                # Create a dictionary for the current entry and adds it to a list
                entry_dict = {"entryid": entryíd, "entryword": entry_name, "text": text.strip(), "type": 0, "qid" : 0} 
                entries.append(entry_dict)
        

with open(TEXT_TO, 'w') as json_file:
    json.dump(entries, json_file, indent=4)
