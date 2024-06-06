import json
import matplotlib.pyplot as plt
import csv
import seaborn as sns   
from sklearn.metrics import confusion_matrix, classification_report
import random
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
            print(f"{i} out of {len(entries)}")
            search_results = self.search_entry(entry['text'])
            results.append((entry["entry_id"],search_results[0]["entry_id"]))
            eval_results.append((entry["text"],search_results[0]["text"])) 

        self.save_results(results, self.output_csv)    
        self.save_results(eval_results, "csv/match_evaluation_volume4_and_2.csv", eval=True)   #Change path depending on where you want to save the evaluation results    
        return results


    def select_random_matches(self, file_path, sample_size=100):
        """Randomly select a sample of matches."""
        with open(file_path, 'r', encoding='utf-8') as file:
            matches = csv.reader(file)
        
            matches = list(matches)

            pairs = [(matches[i], matches[i+1]) for i in range(0, len(matches), 3)] #There is a whitespace between each pair of entries

            random.shuffle(pairs)
        shuffled_lst = [elem for pair in pairs for elem in pair]
        return pairs[:sample_size]

    def manual_evaluation(self,matches):
        """Manually evaluate the matches and collect the results."""
        correct_matches = 0.0
        for match in matches:
            print("\nEntry 1:\n", match[0])
            print("\nEntry 2:\n", match[1])
            label = input("Are these entries correctly matched? (y/n): ").strip().lower()
            correct = 1 if label == 'y' else 0
            correct_matches += correct
        return results/len(matches)
    
    def run(self):
        results = self.search_json_file()
        return results


if __name__ == "__main__":
    # Usage of the class
    with open('settings.json') as f:
        config = json.load(f)[0]
    matcher = EntryMatcher(config)
    #results = matcher.run()

    #For evaluation
    results = matcher.manual_evaluation(matcher.select_random_matches("csv/match_evaluation_volume2_and_4.csv", sample_size=100))
    print(f"Accuracy: {results}")
