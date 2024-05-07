import requests
import json
#This file is currently not used in the pipeline, purpose is to take all entries from wikidata that are locations and save them to a json file
class WikidataQuery:
    def __init__(self, limit=100, max_entries=500):
        self.url = "https://query.wikidata.org/sparql"
        self.limit = limit
        self.max_entries = max_entries
        self.entries = self.load_existing_entries()

    def load_existing_entries(self):
        try:
            with open('data/wikidata_entries.json', 'r', encoding='utf-8') as infile:
                existing_entries = json.load(infile)
                return {entry['entry']: entry for entry in existing_entries}
        except FileNotFoundError:
            print("No existing file found. Creating new one.")
            return {}

    def query_wikidata(self, offset=100):
        query = f"""
        SELECT ?place ?placeLabel ?description ?coord
        WHERE {{
          ?place wdt:P31/wdt:P279* wd:Q618123;  # Instances of geographical locations
                 wdt:P625 ?coord;               # With coordinates
                 rdfs:label ?placeLabel;
                 schema:description ?description.
          FILTER(LANG(?placeLabel) = "sv" && LANG(?description) = "sv")
        }}
        LIMIT {self.limit} OFFSET {offset}
        """
        headers = {
            "User-Agent": "Mozilla/5.0 (X11; Ubuntu; Linux x86_64; rv:50.0) Gecko/20100101 Firefox/50.0",
            "Accept": "application/sparql-results+json"
        }
        response = requests.get(self.url, headers=headers, params={'query': query, 'format': 'json'})
        try:
            return response.json()  # Attempt to parse JSON
        except json.JSONDecodeError as e:
            print("Failed to decode JSON:")
            print(response.text[:500])  # Print part of the response to debug
            return None

    def process_data(self, data):
        if data and data['results']['bindings']:
            for result in data['results']['bindings']:
                entry_name = result['placeLabel']['value']
                description = entry_name + ": " + result['description']['value']
                raw_coord = result['coord']['value']
                cleaned_coord = raw_coord.replace('Point(', '').replace(')', '')
                if entry_name in self.entries:
                    self.entries[entry_name]['entrynbr'] += 1
                else:
                    self.entries[entry_name] = {
                        'entry': entry_name,
                        'text': description,
                        'Coordinates': cleaned_coord,
                        'entrynbr': 1
                    }

    def save_entries_to_json(self):
        with open('data/wikidata_entries.json', 'w', encoding='utf-8') as outfile:
            json.dump(list(self.entries.values()), outfile, ensure_ascii=False, indent=4)
        print("Data has been saved to wikidata_entries.json.")

    def run(self):
        offset = 0
        while offset < self.max_entries:
            data = self.query_wikidata(offset)
            self.process_data(data)
            offset += self.limit
            print(f"Processed {offset} entries.")
        self.save_entries_to_json()

# Run the query
WikidataQuery(limit=100, max_entries=10000).run()
# Path: run_pipeline.py

