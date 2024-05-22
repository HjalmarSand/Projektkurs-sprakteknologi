import json
import matplotlib.pyplot as plt
import csv
from Qdrant_searcher import QdrantSearcher

class EntryMatcher:
    def __init__(self, settings):
        self.collection_name = settings["volume_matcher"]['volume_in_qdrant']
        self.qdrant_searcher = QdrantSearcher(settings)
        self.score_threshold = settings["volume_matcher"]["matcher_threshold"]
        self.volume_json = settings["volume_matcher"]["volume_in_json"]
        self.output_csv = settings["volume_matcher"]["output_path"]

    def search_entry(self, entry_text):
        result = self.qdrant_searcher.search(entry_text)
        return result

    def search_json_file(self):
        """Reads a JSON file and searches for each entry, filters by score threshold."""
        with open(self.volume_json, 'r', encoding='utf-8') as file:
            entries = json.load(file)
        results = []
        i = 0
        for entry in entries:  # Process each entry in the list
            i = i + 1
            print(f"{i} out of {len(entries)}")
            search_results = self.search_entry(entry['text'])
            score = search_results[0].score
            if self.score_threshold < score:
                results.append((entry["entry_id"],search_results[0].payload["entry_id"], score )) #TODO: Implement filtering based on score_threshold
            # Filter results based on the score attribute of each ScoredPoint object
        return results

    def save_results(self, results):
        """Saves the search results into a CSV file if they meet the score threshold."""
        with open(self.output_csv, 'w', newline='', encoding='utf-8') as file:
            writer = csv.writer(file)
            writer.writerow(['Volume 4', 'Volume 2', 'Score'])
            for result in results:
                writer.writerow(result)

    def create_histogram(self, scores, num_matches):
        """Creates and saves a histogram of the score distribution."""
        plt.figure(figsize=(10, 6))
        plt.hist(scores, bins=10, edgecolor='black', weights=[100/num_matches]*len(scores))
        plt.xlabel('Score Intervals')
        plt.ylabel('Percentage of Total Entries')
        plt.title('Score Distribution Histogram')
        plt.savefig('score_distribution_histogram.png')
        plt.show()

    def evaluate(self, results):
        """Evaluates the search results and provides basic statistics."""
        num_matches = len(results)
        if num_matches == 0:
            print("No matches found.")
            return

        total_score = sum(result[2] for result in results)
        avg_score = total_score / num_matches

        scores = [result[2] for result in results]
        min_score = min(scores)
        max_score = max(scores)

        print(f"Number of matches: {num_matches}")
        print(f"Average score: {avg_score:.2f}")

        # Create histogram
        self.create_histogram(scores, num_matches)
        return None
    
    def run(self):
        results = self.search_json_file()
        self.save_results(results)
        return results


if __name__ == "__main__":
    # Usage of the class
    with open('settings.json') as f:
        config = json.load(f)[0]
    matcher = EntryMatcher(config)
    results = matcher.run()
    matcher.evaluate(results)
