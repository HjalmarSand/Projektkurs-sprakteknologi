#Takes a scraped and parsed HTML text and converts it to a JSON entry consisting of an entryid, Entryword, the corresponding text and its QID
import json

entries = {}
#EDITION = "v2" #Is either v2 (Uggleupplagan) or v3 (Fjärde upplagan)
#TEXT_FROM = "html_" + EDITION +  ".txt"
#TEXT_TO = "entries_" + EDITION + ".json"


with open('processed_HTML_text.txt', 'r') as file:
    lines = file.readlines()

i = 0
while i < len(lines):
    if lines[i].startswith("entry:"):
        words = lines[i].split()
        
        if words[1] not in entries:
            #TODO: Get 200 character limit text, find match in Qdrant, get QID and enter it in json entry
            #or, am i supposed to not have type in the Json? Did i misunderstand the purpose of the Json?
            text = ' '.join(words[4:])
            entries[words[1]] = {
                "article_number": words[2],
                "entry_num_on_page": words[3],
                "type": "0"
            }

            

with open(TEXT_TO, 'w') as json_file:
    json.dump(entries, json_file, indent=4)
