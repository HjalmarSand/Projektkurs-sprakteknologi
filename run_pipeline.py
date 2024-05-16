import argparse
from scraper import scraper, text_formater, to_json
from Qdrant_uploader import QdrantUploader
import json

def str_to_bool(value):
    if isinstance(value, bool):
        return value
    if value.lower() in ['true', 't', 'yes', 'y', '1']:
        return True
    elif value.lower() in ['false', 'f', 'no', 'n', '0']:
        return False
    else:
        raise argparse.ArgumentTypeError(f'Boolean value expected but got {value}')

def main():
    print("Welcome to the pipeline!")
    parser = argparse.ArgumentParser(description="Scrape and process articles from runeberg.org.")
    parser.add_argument("volume", type=str, help="The volume to scrape, either 2 or 4")
    parser.add_argument("new_scrape", type=str_to_bool, help="Whether to redownload the articles or not (true/false)")
    args = parser.parse_args()

    with open('settings.json') as f:
        config = json.load(f)[0]

    if args.volume not in ["2", "4"]:
        raise ValueError("Volume must be either 2 or 4")
    if args.new_scrape:
        print("Starting new scrape...")
        scraper(args.volume)

    print("Formatting text...")
    text_formater(args.volume)
    
    print("Creating JSON...")
    to_json(args.volume)

    print("Uploading to Qdrant...")
    QdrantUploader(config).upload_collection()

if __name__ == "__main__":
    main()
