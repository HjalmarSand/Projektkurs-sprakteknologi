import json
import matplotlib.pyplot as plt
import csv
from Qdrant_searcher import QdrantSearcher

class EntryMatcher:
    def __init__(self, settings):
        self.qdrant_searcher = QdrantSearcher(settings)
        self.score_threshold = settings["volume_matcher"]["matcher_threshold"]
        self.volume_json = settings["volume_matcher"]["volume_in_json"]
        self.output_csv = settings["volume_matcher"]["output_path"]

    def search_entry(self, entry_text):
        result = self.qdrant_searcher.search(entry_text)
        return result

    def save_results(self, results, path, eval=False):
        """Saves the search results into a CSV file if they meet the score threshold."""
        with open(path, 'w', newline='', encoding='utf-8') as file:
            writer = csv.writer(file)

            if eval:
                writer.writerow(['Volume 4', 'Volume 2'])
                for result in results:
                    writer.writerow([result[0]])  # Write result[0] on a new row
                    writer.writerow([result[1]])  # Write result[1] on the next row
                    writer.writerow([])  # Optionally, add an empty row for separation
            else:
                writer.writerow(['Volume 4', 'Volume 2', 'Score'])
                for result in results:
                    writer.writerow(result)

    def search_json_file(self):
        """Reads a JSON file and searches for each entry, filters by score threshold."""
        with open(self.volume_json, 'r', encoding='utf-8') as file:
            entries = json.load(file)
        results = []
        eval_results = []
        i = 0
        for entry in entries:  # Process each entry in the list
            i = i + 1
            if i == 100: # For testing purposes, remove this line in production
                break
            print(f"{i} out of {len(entries)}")
            search_results = self.search_entry(entry['text'])
            score = search_results[0].score
            if self.score_threshold < score:
                results.append((entry["entry_id"],search_results[0].payload["entry_id"], score ))
            if self.score_threshold < score < self.score_threshold + 1:
                eval_results.append((entry["text"],search_results[0].payload["text"], score )) 

        self.save_results(results, self.output_csv)    
        self.save_results(eval_results, "csv/match_evaluation_volume2_and_4.csv", eval=True)       
        return results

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

        print(f"Number of matches: {num_matches}")
        print(f"Average score: {avg_score:.2f}")

        # Create histogram
        self.create_histogram(scores, num_matches)
        return None
    
    def run(self):
        results = self.search_json_file()
        return results


if __name__ == "__main__":
    # Usage of the class
    with open('settings.json') as f:
        config = json.load(f)[0]
    matcher = EntryMatcher(config)
    results = matcher.run()
