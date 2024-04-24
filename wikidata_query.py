import requests

def search_wikidata(search_term, language='sv', limit=50):
    """Searches Wikidata for the given term using the specified language."""
    url = 'https://www.wikidata.org/w/api.php'
    params = {
        'action': 'wbsearchentities',
        'format': 'json',
        'language': language,
        'type': 'item',
        'search': search_term,
        'limit': limit
    }
    response = requests.get(url, params=params)
    return response.json()

def get_entity_details(entity_ids):
    """Fetches details for a list of entity IDs from Wikidata."""
    url = 'https://www.wikidata.org/w/api.php'
    params = {
        'action': 'wbgetentities',
        'format': 'json',
        'ids': '|'.join(entity_ids),
        'props': 'claims'  # We're only interested in the claims to check for coordinates (P625)
    }
    response = requests.get(url, params=params)
    return response.json()

def filter_locations(entities):
    """Filters entities to find those that are locations based on having geographical coordinates (P625)."""
    locations = []
    details = get_entity_details([entity['id'] for entity in entities['search']])
    for entity_id, data in details['entities'].items():
        # Check if the entity has the P625 property (geographic coordinates)
        if 'P625' in data['claims']:
            locations.append(data)
        if len(locations) == 5:  # Stop once we have 5 locations
            break
    return locations

# Example usage
search_term = "Stockholm"  # Example search term
search_results = search_wikidata(search_term)
locations = filter_locations(search_results)

# Print the results
for location in locations:
    print(f"{location['labels']['en']['value']} ({location['id']}): {location['claims']['P625'][0]['mainsnak']['datavalue']['value']['latitude']}, {location['claims']['P625'][0]['mainsnak']['datavalue']['value']['longitude']}")
