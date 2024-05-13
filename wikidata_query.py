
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
        'search': search_term,
        'limit': '5'  # Limit the number of search results to 5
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

def get_description_and_locations_details(search_entry):
    entities = search_wikidata(search_entry)
    details = get_entity_details([entity['id'] for entity in entities['search']])

    description_and_location_details = []

    for entity_id, data in details['entities'].items():
        label = data.get('labels', {}).get('sv', {}).get('value', 'No label available')
        description = data.get('descriptions', {}).get('sv', {}).get('value', 'No description available')
        claims = data.get('claims', {})
        coordinate_claim = claims.get('P625', [])
        
        if coordinate_claim:  # Check if there is a coordinate claim
            latitude = coordinate_claim[0]['mainsnak']['datavalue']['value']['latitude']
            longitude = coordinate_claim[0]['mainsnak']['datavalue']['value']['longitude']
            #print(f"{label} ({entity_id}): {description} - Coordinates: {latitude}, {longitude}")
            description_and_location_details.append((description, latitude, longitude))
        else:
            #print(f"{label} ({entity_id}) does not have geographic coordinates. Description: {description}")
            description_and_location_details.append((description, None, None))
    return description_and_location_details
        

# Example usage
description_and_location_details = get_description_and_locations_details('Stockholm')
print(description_and_location_details)

# To use with qdrant, loop through json and make a search with the head word. Create a qdrant collection with the descriptions and headwords for the queries, then compare the descriptions in from dictionaries json to the descriptions in wikidata, if a match has been found according to a certain threshold, pair the headwords with the matched wikidata entity with their corresponding coordinates.
