import json
import requests
import torch
from sklearn.metrics.pairwise import cosine_similarity
from transformers import AutoModel, AutoTokenizer  # Assuming use of transformers

class WikidataSearch:
    def __init__(self, language='sv', max_candidates=5, model_name='bert-base-multilingual-cased'):
        self.base_url = 'https://www.wikidata.org/w/api.php'
        self.language = language
        self.max_candidates = max_candidates     
        self.tok = AutoTokenizer.from_pretrained('KB/bert-base-swedish-cased-ner', use_fast=False)
        self.model = AutoModel.from_pretrained('KB/bert-base-swedish-cased-ner')


    def search_wikidata(self, search_term):
        params = {
            'action': 'wbsearchentities',
            'format': 'json',
            'language': self.language,
            'type': 'item',
            'search': search_term,
            'limit': self.max_candidates
        }
        response = requests.get(self.base_url, params=params)
        return response.json()

    def get_entity_details(self, entity_ids):
        params = {
            'action': 'wbgetentities',
            'format': 'json',
            'ids': '|'.join(entity_ids),
            'props': 'claims|labels|descriptions',
            'languages': self.language
        }
        response = requests.get(self.base_url, params=params)
        return response.json()

    def get_description_and_locations(self, search_entry):
        entities = self.search_wikidata(search_entry)
        if 'search' in entities and entities['search']:  # Check if there are search results
            details = self.get_entity_details([entity['id'] for entity in entities['search']])
            if 'entities' in details:  # Check if the entities key is in the details
                description_and_location_details = []
                for entity_id, data in details['entities'].items():
                    label = data.get('labels', {}).get(self.language, {}).get('value', 'No label available')
                    description = data.get('descriptions', {}).get('sv', {}).get('value', 'Beskrivning saknas')
                    if description == 'Beskrivning saknas':
                        description = data.get('descriptions', {}).get('eng', {}).get('value', 'No description available')
                    claims = data.get('claims', {})
                    coordinate_claim = claims.get('P625', [])

                    latitude, longitude = None, None
                    if coordinate_claim:
                        latitude = coordinate_claim[0]['mainsnak']['datavalue']['value']['latitude']
                        longitude = coordinate_claim[0]['mainsnak']['datavalue']['value']['longitude']
                        description_and_location_details.append((entity_id, label, description, latitude, longitude))
                return description_and_location_details
        return []  # Return an empty list if no entities are found or if 'search' is not in the response

    def encode_text(self, text):
        encoded_inputs = self.tok(text, return_tensors="pt", padding=True, truncation=True, max_length=512)
        with torch.no_grad():
            outputs = self.model(**encoded_inputs)
        embeddings = outputs.last_hidden_state.mean(dim=1)
        return embeddings.squeeze().numpy()  # Assuming numpy array for compatibility with sklearn
        
    def search_wikidata_by_json(self, file_path):
        with open(file_path, 'r', encoding='utf-8') as file:
            entries = json.load(file)

        results = []
        for entry in entries:
            best_similarity = 0
            best_result = None
            entry_text = self.encode_text(entry['text'])
            descriptions = self.get_description_and_locations(entry['entry'])

            for qid, label, description, latitude, longitude in descriptions:
                label_encoded = self.encode_text(label)
                similarity = cosine_similarity([entry_text], [label_encoded])[0][0]
                if similarity > best_similarity:
                    best_similarity = similarity
                    best_result = (qid, label, description, latitude, longitude)

            if best_result:
                result = [(best_result[0], best_result[1], best_result[2], best_result[3], best_result[4], entry['entry_id'])]
                results.append(result)
            else:
                results.append([])  # Append an empty list or some placeholder to indicate no match was found

        return results
# Example usage
if __name__ == "__main__": 
    wikidata = WikidataSearch(language='sv', max_candidates=5)
    search_results = wikidata.search_wikidata_by_json('data/entries_JSON_volume4.json')
    print(search_results)
