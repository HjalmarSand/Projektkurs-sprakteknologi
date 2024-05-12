import json
import csv
from neural_searcher import NeuralSearcher

class EntryMatcher:
    def __init__(self, collection_name, score_threshold=0.95):
        self.collection_name = "collection_volume" + collection_name
        self.searcher = NeuralSearcher(collection_name)
        self.score_threshold = score_threshold

    def search_entry(self, entry_text):
        result = self.searcher.search(entry_text)
        return result

    def search_json_file(self, file_path):
        """Reads a JSON file and searches for each entry, filters by score threshold."""
        with open(file_path, 'r', encoding='utf-8') as file:
            entries = json.load(file)
        results = []
        for entry in entries:  # Process each entry in the list
            search_results = self.search_entry(entry['text'])
            # Filter results based on the score attribute of each ScoredPoint object
            results.append((entry["entry_id"],search_results[0].payload["entry_id"])) #TODO: Implement filtering based on score_threshold
        return results

    def save_results(self, results, file_path):
        """Saves the search results into a CSV file if they meet the score threshold."""
        with open(file_path, 'w', newline='', encoding='utf-8') as file:
            writer = csv.writer(file)
            writer.writerow(['Volume 4', 'Volume 2'])
            for result in results:
                writer.writerow(result)

if __name__ == "__main__":
    # Usage of the class
    matcher = EntryMatcher("collection_volume2", score_threshold=0.8)
    results = matcher.search_json_file("data/entries_JSON_volume4.json")
    print("Results:")
    print(results[0])

    # Optionally save the results to a file
    matcher.save_results(results, "data/matches_volume2_and_4.csv")
