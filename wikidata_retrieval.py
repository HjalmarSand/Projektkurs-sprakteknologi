import requests #Wikidatas own lib

#Goal: Get the corresponding swedish wikidata entry corresponding to locations in Qdrant collection

import requests

def query_wikidata(sparql_query):
    url = 'https://query.wikidata.org/sparql'
    headers = {
        'User-Agent': 'Mozilla/5.0 (X11; Ubuntu; Linux x86_64; rv:52.0) Gecko/20100101 Firefox/52.0',
        'Accept': 'application/json'
    }
    response = requests.get(url, headers=headers, params={'format': 'json', 'query': sparql_query})
    data = response.json()
    return data

# SPARQL query to fetch Swedish entries with coordinates
sparql_query = """
SELECT ?item ?itemLabel ?coordinates WHERE {
  ?item wdt:P17 wd:Q34;        # The item is in Sweden
        wdt:P625 ?coordinates. # The item has coordinate location data
  SERVICE wikibase:label { bd:serviceParam wikibase:language "[AUTO_LANGUAGE],en". }
}
LIMIT 1000
"""

# Execute the query
results = query_wikidata(sparql_query)

# Process and print results
for result in results["results"]["bindings"]:
    item = result["item"]["value"]
    label = result["itemLabel"]["value"]
    coordinates = result["coordinates"]["value"]
    print(f"{label} ({item}): Coordinates = {coordinates}")


