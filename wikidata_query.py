import json
import requests
import torch
from sklearn.metrics.pairwise import cosine_similarity
from transformers import AutoModel, AutoTokenizer  # Assuming use of transformers

#TODO: If we dont find a description in swedish, we should try to find one in english and translate it to swedish?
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
    
    def search_wikidata_by_json(self, file_path, similarity_threshold=0.8):
        with open(file_path, 'r', encoding='utf-8') as file:
            entries = json.load(file)

        results = []
        for entry in entries:
            best_similarity = similarity_threshold #If we dont find any scores above this, we will not save any result
            best_result = None
            entry_text = self.encode_text(entry['text'])
            descriptions = self.get_description_and_locations(entry['entry'])
            found_same_name = False
            for qid, label, description, latitude, longitude in descriptions:
                label_encoded = self.encode_text(label + description)
                similarity = cosine_similarity([entry_text], [label_encoded])[0][0]

                if similarity > best_similarity: #If we find the same name, it will overwrite the previous result if similiarity is higher
                    if label == entry['entry']:
                        best_result = (qid, latitude, longitude)
                        best_similarity = similarity
                        found_same_name = True
                    elif label != 'No label available' and found_same_name == False: #If we have not found a result with the same name, we will save the first result with a different name
                        best_result = (qid, latitude, longitude)
                        best_similarity = similarity
                        

            if best_result:
                result = (best_result[0], entry['entry'] + entry['text'], best_result[1], best_result[2], entry['entry_id'])
                results.append(result)

        return results
    
    def save_results_to_json(self, file_path):
        results = wikidata.search_wikidata_by_json('data/entries_JSON_volume4.json')
        transformed_data = []
        for entry in results:
            transformed_entry = {
                "text": entry[1],  # Assuming you want to format the text this way
                "is_loc": 1,  # Assuming all entries are locations
                "qid": entry[0],
                "latitude": entry[2],
                "longitude": entry[3], 
                "entry_id": entry[4],
            }
            transformed_data.append(transformed_entry)

        # Save to a JSON file
        with open(file_path, 'w', encoding='utf-8') as file:
            json.dump(transformed_data, file, ensure_ascii=False, indent=4)

    def evaluate():
        #TODO
        return None
    

# Example usage
if __name__ == "__main__": 
    wikidata = WikidataSearch(language='sv', max_candidates=5)
    wikidata.save_results_to_json('formatted_data.json')