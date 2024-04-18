import argparse
from scraper import scraper
from text_formater import text_formater
from to_json import to_json

def main():
    parser = argparse.ArgumentParser(description="Scrape and process articles from runeberg.org.")
    parser.add_argument("volume", type=str, help="The starting article number to scrape")
    args = parser.parse_args()

    #Scraping the requested volume
    scraper(args.volume)

    #Formatting the text to prepare it for JSON-conversion
    text_formater(args.volume)

    #Converting the text to a JSON-file
    to_json(args.volume)



if __name__ == "__main__":
    main()