import requests
import json

def query_wikidata(offset, limit=100):
    url = "https://query.wikidata.org/sparql"
    query = f"""
    SELECT ?place ?placeLabel ?description ?coord
    WHERE {{
      ?place wdt:P31/wdt:P279* wd:Q618123;  # Instances of geographical locations
             wdt:P625 ?coord;               # With coordinates
             rdfs:label ?placeLabel;
             schema:description ?description.
      FILTER(LANG(?placeLabel) = "sv" && LANG(?description) = "sv")
    }}
    LIMIT {limit} OFFSET {offset}
    """
    headers = {
        "User-Agent": "Mozilla/5.0 (X11; Ubuntu; Linux x86_64; rv:50.0) Gecko/20100101 Firefox/50.0",
        "Accept": "application/sparql-results+json"
    }
    response = requests.get(url, headers=headers, params={'query': query, 'format': 'json'})
    try:
        return response.json()  # Attempt to parse JSON
    except json.JSONDecodeError as e:
        print("Failed to decode JSON:")
        print(response.text[:500])  # Print part of the response to debug
        return None

def main():
    offset = 0
    limit = 100
    entries = {}
    max_entries = 10
    # Load existing data if file exists
    try:
        with open('wikidata_entries.json', 'r', encoding='utf-8') as infile:
            existing_entries = json.load(infile)
            for entry in existing_entries:
                entries[entry['entry']] = entry
    except FileNotFoundError:
        print("No existing file found. Creating new one.")

    while offset < max_entries:
        data = query_wikidata(offset, limit)
        if data and data['results']['bindings']:
            for result in data['results']['bindings']:
                entry_name = result['placeLabel']['value']
                description = result['description']['value']
                # Process coordinates to remove "Point" and parentheses
                raw_coord = result['coord']['value']
                cleaned_coord = raw_coord.replace('Point(', '').replace(')', '')
                if entry_name in entries:
                    entries[entry_name]['entrynbr'] += 1
                else:
                    entries[entry_name] = {
                        'entry': entry_name,
                        'text': description,  
                        'Coordinates': cleaned_coord,  # Adding cleaned coordinates
                        'entrynbr': 1
                    }
            offset += limit
        else:
            break

    # Save to JSON file
    with open('wikidata_entries.json', 'w', encoding='utf-8') as outfile:
        json.dump(list(entries.values()), outfile, ensure_ascii=False, indent=4)
    
    print("Data has been saved to wikidata_entries.json.")

if __name__ == "__main__":
    main()
