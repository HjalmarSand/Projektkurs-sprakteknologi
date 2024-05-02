import argparse
from scraper import scraper, text_formater, to_json
from Qdrant_uploader import Qdrant_uploader
from wikidata_tojson import WikidataQuery

# Beatiful soup required

def main():
    print("Welcome to the pipeline!")
    parser = argparse.ArgumentParser(description="Scrape and process articles from runeberg.org.")
    parser.add_argument("volume", type=str, help="The volume to scrape, either 2,4 or wikidata")
    parser.add_argument("new_scrape", type=bool, help="Whether to redownload the articles or not")

    args = parser.parse_args()
    if args.volume not in ["2", "4", "wikidata"]:
        raise ValueError("Volume must be either 2, 4 or wikidata")
    elif args.volume == "wikidata":
        WikidataQuery(limit=100, max_entries=500).run()
    else:
        #Scraping the requested volume
        if args.new_scrape:
            scraper(args.volume)

        #Formatting the text to prepare it for JSON-conversion
        text_formater(args.volume)

        #Converting the text to a JSON-file
        to_json(args.volume)

    #Uploading the JSON-file to Qdrant
    Qdrant_uploader().upload_collection(args.volume)



if __name__ == "__main__":
    main()