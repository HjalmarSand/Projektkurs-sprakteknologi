def levenshtein_distance(s1, s2):
    if len(s1) < len(s2):
        return levenshtein_distance(s2, s1)

    # if one of the strings is empty
    if len(s1) == 0:
        return len(s2)
    if len(s2) == 0:
        return len(s1)

    # create two work vectors of integer distances
    previous_row = range(len(s2) + 1)
    for i, c1 in enumerate(s1):
        current_row = [i + 1]
        for j, c2 in enumerate(s2):
            insertions = previous_row[j + 1] + 1   # j+1 instead of j since previous_row and current_row are one character longer
            deletions = current_row[j] + 1         # than s2
            substitutions = previous_row[j] + (c1 != c2)  # cost of substitutions
            current_row.append(min(insertions, deletions, substitutions))
        previous_row = current_row
    
    return previous_row[-1]

def calculate_edit_distance_threshold(word_length, percentage=0.20, min_threshold=1, max_threshold=3):
    if word_length <= 5: # We have less than 4 here because we always have the <br> tag in the text, and we actually want the edit distance threshold to be 0 when we have a 1 letter word
        return 0  # Optionally handle empty strings explicitly
    # Calculate threshold based on percentage
    calculated_threshold = int(word_length * percentage)
    # Apply minimum and maximum limits
    return max(min_threshold, min(max_threshold, calculated_threshold))


def find_closest_word(misspelled_word, word_list):
    closest_word = None
    min_distance = float('inf')
    index = 0
    for word in word_list:
        distance = levenshtein_distance(misspelled_word, word)
        if distance < min_distance:
            min_distance = distance
            closest_word = word
            best_match_index = index
        index += 1


    threshold = calculate_edit_distance_threshold(len(misspelled_word))

    if min_distance > threshold:
        return None, best_match_index
    return closest_word, best_match_index



# Example usage
#swedish_words = ['hej', 'bil', 'hus', 'katt', 'hund', 'g']
#misspelled = 'he'
#closest = find_closest_word(misspelled, swedish_words)
#print("Did you mean:", closest)

