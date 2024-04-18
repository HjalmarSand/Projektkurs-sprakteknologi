import json

def to_json(volume):
    entries = {}

    with open("scraped_formated_volume"  + volume + ".txt", 'r', encoding='utf-8') as file:
        lines = file.readlines()

    i = 0
    while i < len(lines):
        line = lines[i].strip()
        if line.startswith("entry:"):
            words = line.split()
            entry = words[1]
            entry_id = words[2]
            
            if entry not in entries:
                text = entry + ' ' + ' '.join(words[3:])
                i += 1

                # Collect additional lines until text exceeds 200 characters or another entry is started
                while i < len(lines) and not lines[i].strip().startswith("entry:"):
                    additional_text = lines[i].strip()
                    if len(text) + len(additional_text) + 1 <= 200:
                        text += " " + additional_text
                    else:
                        text += " " + additional_text[:200 - len(text)]
                        break
                    i += 1
                i -= 1  # Adjust index to check the next line in the next iteration
                
                entries[entry] = {
                    "entry_id": entry_id,
                    "entry": entry,
                    "text": text,
                    "qid": "0",  # assuming qid needs to be determined or updated later
                    "type": "0"  # assuming type needs to be determined or updated later
                }
        i += 1

    with open("entries_JSON_volume" + volume + ".json", 'w', encoding='utf-8') as json_file:
        json.dump(entries, json_file, indent=4, ensure_ascii=False)
