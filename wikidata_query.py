import requests

import requests

# TODO: Add method for filtering out entities without coordinates
# TODO: Limit the number of candidates to a certain number, maybe 5

def search_wikidata(search_term, language='sv'):
    url = 'https://www.wikidata.org/w/api.php'
    params = {
        'action': 'wbsearchentities',
        'format': 'json',
        'language': language,
        'type': 'item',
        'search': search_term
    }
    response = requests.get(url, params=params)
    return response.json()

def get_entity_details(entity_ids):
    url = 'https://www.wikidata.org/w/api.php'
    params = {
        'action': 'wbgetentities',
        'format': 'json',
        'ids': '|'.join(entity_ids),
        'props': 'claims|labels|descriptions',
        'languages': 'sv'  # Assuming you want labels in English
    }
    response = requests.get(url, params=params)
    return response.json()

def print_locations_details(entities):
    details = get_entity_details([entity['id'] for entity in entities['search']])
    for entity_id, data in details['entities'].items():
        label = data.get('labels', {}).get('sv', {}).get('value', 'No label available')
        description = data.get('descriptions', {}).get('sv', {}).get('value', 'No description available')
        claims = data.get('claims', {})
        coordinate_claim = claims.get('P625', [])
        
        if coordinate_claim:  # Check if there is a coordinate claim
            latitude = coordinate_claim[0]['mainsnak']['datavalue']['value']['latitude']
            longitude = coordinate_claim[0]['mainsnak']['datavalue']['value']['longitude']
            print(f"{label} ({entity_id}): {description} - Coordinates: {latitude}, {longitude}")
        else:
            print(f"{label} ({entity_id}) does not have geographic coordinates. Description: {description}")


# Example usage
#search_results = search_wikidata('Stockholm')
search_results = search_wikidata('A')
print_locations_details(search_results)
