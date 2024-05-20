import requests
import re
import json
import unicodedata
from bs4 import BeautifulSoup

from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

# Own classes
from spell_checker import find_closest_word

def requests_retry_session(retries=5, backoff_factor=0.3, status_forcelist=(500, 502, 504), session=None):
    session = session or requests.Session()
    retry = Retry(
        total=retries,
        read=retries,
        connect=retries,
        backoff_factor=backoff_factor,
        status_forcelist=status_forcelist,
        allowed_methods=frozenset(['GET', 'POST'])  # Updated from 'method_whitelist' to 'allowed_methods'
    )
    adapter = HTTPAdapter(max_retries=retry)
    session.mount('http://', adapter)
    session.mount('https://', adapter)
    return session


def get_url(base_url, artcl_num):
    return f"{base_url}{artcl_num}.html"

def clean_text(input_string):
    # Regex pattern to find numeric values followed by a dot (and possibly whitespace)
    numeric_pattern = r'\s*\d+\.\s*'
    # Regex pattern to find and remove content within square brackets, including preceding spaces
    bracket_pattern = r'\s*\[.*?\]'
    # Regex pattern to find and remove numeric values followed by a closing parenthesis
    number_parenthesis_pattern = r'\s*\d+\)\s*'
    # Regex pattern to remove the specific apostrophe-like character
    special_apostrophe_pattern = r'’'

    # Remove numeric values followed by a dot
    intermediate_cleaned_string = re.sub(numeric_pattern, ' ', input_string)
    # Remove content within brackets and any preceding whitespace
    intermediate_cleaned_string = re.sub(bracket_pattern, '', intermediate_cleaned_string)
    # Remove numeric followed by a closing parenthesis and any surrounding whitespace
    cleaned_string = re.sub(number_parenthesis_pattern, '', intermediate_cleaned_string)
    # Remove the special apostrophe-like character
    cleaned_string = re.sub(special_apostrophe_pattern, '', intermediate_cleaned_string)
    
    
    # Additional clean-up to handle cases like multiple commas, especially following removed text
    # Remove any additional spaces around commas and multiple commas if necessary
    cleaned_string = re.sub(r'\s*,\s*', ', ', cleaned_string)  # Normalize spaces around commas
    cleaned_string = re.sub(r',\s*,', ', ', cleaned_string)  # Handle consecutive commas

    return cleaned_string

def get_entries_from_index_on_page(page_text):
    regex_pattern = r'\-\s*(.+)'

    record_words = False
    entries = []

    for line in page_text.splitlines():
        # Finding entry words from page indexer if index line found
        if record_words:
            if line.startswith(" - "):
                match = re.search(regex_pattern, line)
                if match:
                    entry = match.group(1).strip()
                    entries.append(entry)
            else:
                # Here we must have found all the entries on this page
                cleaned_entries = [clean_text(s) for s in entries]
                return cleaned_entries

        # Finding the index line, preparing for entry extraction
        if line.startswith("- <b>On this page / på denna sida</b>"):
            record_words = True

#def normalize_chars(input_string):
    # Normalize to NFKD, which splits characters and diacritics
#    normalized_string = unicodedata.normalize('NFKD', input_string)
    # Reconstruct the string without diacritics
#    return ''.join([c for c in normalized_string if not unicodedata.combining(c)])

def scrapeVolumePage(page_text, all_text, artcl_num, sub_volume_num):
    entries_on_page_from_index = get_entries_from_index_on_page(page_text)

    regex_pattern = r'^<br><b>(.*?)</b>'
    start, end = page_text.find("<!-- mode=normal -->") + len("<!-- mode=normal -->"), page_text.find("<!-- NEWIMAGE2 -->")
    if start != -1 and end != -1:
        page_text = "<br>" + page_text[start:end]
    else:
        # If we cant find entries on the page we just want to continue to next
        return all_text

    entry_on_page = 0
    look_for_index = 0
    for line in page_text.splitlines():

        line = clean_text(line)
        # Check if the line contains a bold entry word and if so we have found an entry
        bold_matches_in_line = list(re.finditer(regex_pattern, line))
        if bold_matches_in_line:
            for match in bold_matches_in_line:
                matched_text = match.group(1)
                modified_line = re.sub(regex_pattern, f"entry: {matched_text} {sub_volume_num}_{artcl_num}_{entry_on_page}", line)
                entry_on_page += 1
                look_for_index += 1
                all_text += modified_line + '\n'
            continue
        #else:
        #    all_text += line + '\n'
        
        # If there is no bold match but we dont have any index to rely on, or we have passed the length of the index we just continue to next line
        if entries_on_page_from_index == None:
            all_text += line + '\n'
            continue
        # we need to break these two evaluations appart so that we avoid len of None issue
        elif look_for_index >= len(entries_on_page_from_index):
            all_text += line + '\n'
            continue

        found_entry = False
        line_parts = line.split(" ")
        for i in range(5):
        # We prepare for edit distance comparison between the text on the line and the index words
            #num_spaces_in_entry_word = entries_on_page[look_for_index + min(i, len(entries_on_page) - 1 - look_for_index)].count(" ")
            line_parts = line.split(" ")
            look_for_string = " ".join(line_parts[:min(i, len(line_parts) - 1) + 1])
            
            # We look 2 index words ahead from the currently searched index word
            closest_word, best_match_index = find_closest_word(look_for_string, ["<br>" + entries_on_page_from_index[look_for_index], "<br>" + entries_on_page_from_index[look_for_index + min(1, len(entries_on_page_from_index) - 1 - look_for_index)], "<br>" + entries_on_page_from_index[look_for_index + min(2, len(entries_on_page_from_index) - 1 - look_for_index)]])

            if closest_word:
                break


        if closest_word:
            look_for_string_escaped = re.escape(look_for_string)

            # Use the escaped string in your regex substitution
            modified_line = re.sub(look_for_string_escaped, f"entry: {look_for_string[4:]} {artcl_num}_{entry_on_page}", line)

            all_text += modified_line + '\n'
            entry_on_page += 1

            found_entry = True
                
            look_for_index += (best_match_index + 1)

            if look_for_index >= len(entries_on_page_from_index):
                break

        if not found_entry:
            all_text += line + '\n'
        
    return all_text


"Deprecated, volume 4 also has some bold text later in the dictionary so we can just use the utility of volume 2 scraper"
"""def scrapeVolume4Page(page_text, all_text, artcl_num, sub_volume_num):
    entries_on_page = get_entries_from_index_on_page(page_text)
    if entries_on_page == None:
        return all_text

    entry_on_page = 0
    look_for_index = 0
    start, end = page_text.find("<!-- mode=normal -->") + len("<!-- mode=normal -->"), page_text.find("<!-- NEWIMAGE2 -->")

    if start != -1 and end != -1:
        page_text = "<br>" + page_text[start:end]
    else:
        # If we cant find entries on the page we just want to continue to next
        return all_text
    
    for line in page_text.splitlines():
        
        #if not clean_text(line) == line:
        #    print("Cleaned line: " + clean_text(line))
            #only for break point
        #    t = 0

        line = clean_text(line)

        found_entry = False
        line_parts = line.split(" ")
        for i in range(5):
        # We prepare for edit distance comparison between the text on the line and the index words
            #num_spaces_in_entry_word = entries_on_page[look_for_index + min(i, len(entries_on_page) - 1 - look_for_index)].count(" ")
            line_parts = line.split(" ")
            look_for_string = " ".join(line_parts[:min(i, len(line_parts) - 1) + 1])
            
            # We look 2 index words ahead from the currently searched index word
            closest_word, best_match_index = find_closest_word(look_for_string, ["<br>" + entries_on_page[look_for_index], "<br>" + entries_on_page[look_for_index + min(1, len(entries_on_page) - 1 - look_for_index)], "<br>" + entries_on_page[look_for_index + min(2, len(entries_on_page) - 1 - look_for_index)]])

            if closest_word:
                break
       
        if closest_word:
            # Escape special characters in the regex pattern
            look_for_string_escaped = re.escape(look_for_string)

            # Use the escaped string in your regex substitution
            modified_line = re.sub(look_for_string_escaped, f"entry: {look_for_string[4:]} {sub_volume_num}_{artcl_num}_{entry_on_page}", line)

            all_text += modified_line + '\n'
            entry_on_page += 1

            found_entry = True
                
            look_for_index += (best_match_index + 1)

            if look_for_index >= len(entries_on_page):
                break

        if not found_entry:
            all_text += line + '\n'
        
    return all_text"""

def scraper(volume):
    with open("training_data.txt", 'w', encoding='utf-8') as f:
            f.write("")
    print("Starting scrape for volume " + volume + "...")
    volume_unicode_letter = 'a'
    sub_volume_num = 1
    if volume == "2":
        letter_before_volume = 'b'
        base_url = "https://runeberg.org/nf" + letter_before_volume + volume_unicode_letter + "/"
        artcl_num = "0013"
    elif volume == "4":
        letter_before_volume = 'f'
        # TODO: Remove this temp code------------------
        #letter_before_volume = 'f'
        #volume_unicode_letter = 't'
        #--------------
        base_url = "https://runeberg.org/nf" + letter_before_volume + volume_unicode_letter + "/"
        artcl_num = "0011"
        # TODO: Remove this temp code------------------
        #artcl_num = "0900"
        # ------------
    else:
        print("Invalid volume number. Please enter either '2' or '4'.")
        return 1

    all_text = ""  # Store all text to process at the end
    session = requests_retry_session()

    while True:
        # TODO: Remove this temp code------------------
        #artcl_num = "0900"
        # ------------
        url = get_url(base_url, artcl_num)
        #response = requests.get(url)
        response = session.get(url) # Use the retry session to handle failed requests

        if response.status_code != 200:
            soup = BeautifulSoup(all_text, 'html.parser')
            cleaned_text = soup.get_text(separator='\n')
            with open("data/scraped_volume" + str(volume) + ".txt", 'a', encoding='utf-8') as f:
                f.write(cleaned_text)

            all_text = ""  # Reset all_text for the next volume

            print(artcl_num + " scraped")
            print("Sub-volume up to " + str(sub_volume_num) + " of dictionary volume " + volume + " scraped and saved to file.")

            sub_volume_num += 1

            if volume == "2":
                if letter_before_volume == 'c' and volume_unicode_letter == 'r':
                    break

                artcl_num = "0013"
                if volume_unicode_letter == 't': # for some reason the volume 4 goes from a to t and then switches the 2nd last letter in the base url
                    volume_unicode_letter = 'a'
                    letter_before_volume = 'c'
                else:
                    volume_unicode_letter = chr(ord(volume_unicode_letter) + 1)
            else:
                # if we have previously reached the last volume for the 4th edition we break
                if letter_before_volume == 'g' and volume_unicode_letter == 'b':
                    break

                artcl_num = "0011"
                if volume_unicode_letter == 't': # for some reason the volume 4 goes from a to t and then switches the 2nd last letter in the base url
                    letter_before_volume = 'g'
                    volume_unicode_letter = 'a'
                else:
                    volume_unicode_letter = chr(ord(volume_unicode_letter) + 1)

            base_url = "https://runeberg.org/nf" + letter_before_volume + volume_unicode_letter + "/"
            url = get_url(base_url, artcl_num)
            response = session.get(url) # Use the retry session to handle failed requests
            
            #break  # Exit loop if failed request

        text = response.text
        #with open("data/scraped_volume" + volume + ".txt", 'w', encoding='utf-8') as f:
        #        f.write(text)
        # Extract specific part

        # Process each line
        #if volume == "2":
        all_text = scrapeVolumePage(text, all_text, artcl_num, sub_volume_num)
        #else:
        #    all_text = scrapeVolume4Page(text, all_text, artcl_num, sub_volume_num)
            
        if artcl_num == "0900":
            # Use BeautifulSoup to clean up the entire text
            # We clean the text and write it for each new volume so that not all progress is lost in case of a crash
            soup = BeautifulSoup(all_text, 'html.parser')
            cleaned_text = soup.get_text(separator='\n')

            with open("data/scraped_volume" + str(volume) + ".txt", 'a', encoding='utf-8') as f:
                f.write(cleaned_text)

            all_text = ""  # Reset all_text for the next volume

            print(artcl_num + " scraped")
            print("Sub-volume up to " + str(sub_volume_num) + " of dictionary volume " + volume + " scraped and saved to file.")

            sub_volume_num += 1

            if volume == "2":
                if letter_before_volume == 'c' and volume_unicode_letter == 'r':
                    break

                artcl_num = "0013"
                if volume_unicode_letter == 't': # for some reason the volume 4 goes from a to t and then switches the 2nd last letter in the base url
                    volume_unicode_letter = 'a'
                    letter_before_volume = 'c'
                else:
                    volume_unicode_letter = chr(ord(volume_unicode_letter) + 1)
            else:
                # if we have previously reached the last volume for the 4th edition we break
                if letter_before_volume == 'g' and volume_unicode_letter == 'b':
                    break

                artcl_num = "0011"
                if volume_unicode_letter == 't': # for some reason the volume 4 goes from a to t and then switches the 2nd last letter in the base url
                    letter_before_volume = 'g'
                    volume_unicode_letter = 'a'
                else:
                    volume_unicode_letter = chr(ord(volume_unicode_letter) + 1)

            base_url = "https://runeberg.org/nf" + letter_before_volume + volume_unicode_letter + "/"
        else:
            # Increment article number
            print(artcl_num + " scraped")
            artcl_num = str(int(artcl_num) + 1).zfill(4)
            


         
         #TODO: Remove this temp code 
        #if artcl_num == "0015":
        #    soup = BeautifulSoup(all_text, 'html.parser')
        #    cleaned_text = soup.get_text(separator='\n')
        #    with open("data/scraped_volume" + volume + ".txt", 'w', encoding='utf-8') as f:
        #        f.write(cleaned_text)
        #    break

    # Use BeautifulSoup to clean up the entire text
    #soup = BeautifulSoup(all_text, 'html.parser')
    #cleaned_text = soup.get_text(separator='\n')

    # Write the cleaned text to a file
    #with open("data/scraped_volume" + volume + ".txt", 'w', encoding='utf-8') as f:
    #    f.write(cleaned_text)

    return cleaned_text

def text_formater(volume):
    with open("data/scraped_volume" + volume + ".txt", 'r', encoding='utf-8') as file:
        # Initialize an empty list to hold processed lines
        processed_lines = []
        newline_count = 0

        # Loop through each line, checking if it's empty or not
        for line in file.readlines():
            if line.strip():  # If the line is not empty (ignoring whitespace)
                # Add the non-empty line to the list, ensuring it ends with a space for proper joining
                if newline_count > 1 and line.startswith("entry:"):
                    processed_lines.append('\n' + line)
                else:
                    processed_lines.append(line)
                newline_count = 0
            else:  # If the line is empty, it indicates a paragraph break
                newline_count += 1

        # Join the processed lines, adding a space between lines that are part of the same paragraph
        processed_text = ' '.join(processed_lines)

        with open("data/scraped_formated_volume"  + volume + ".txt", 'w', encoding='utf-8') as output_file:
            output_file.write(processed_text)

        #print(processed_text)

def parse_entry(sentence):
    # Regex pattern to capture the entry word(s), ID, and the following sentence
    match = re.match(r'entry: (.+?) (\d+_\d+_\d+)(,? ?)(.+)', sentence)
    if match:
        entry_word = match.group(1)  # The entry word(s)
        entry_id = match.group(2)    # The entry ID
        description = match.group(3) # The sentence describing the entry
        return entry_word, entry_id, entry_word + " " + description
    return None, None, None  # Return None if no match is found

def to_json(volume):
    entries = []

    with open("data/scraped_formated_volume" + volume + ".txt", 'r', encoding='utf-8') as file:
        lines = file.readlines()

    i = 0
    while i < len(lines):
        line = lines[i].strip()
        if line.startswith("entry:"):
            entry, entry_id, text = parse_entry(line)
            i += 1

            if (entry, entry_id, text) == (None, None, None):
                continue

            # Collect additional lines until text exceeds 200 characters or another entry is started
            while i < len(lines) and not lines[i].strip().startswith("entry:"):
                additional_text = lines[i].strip()
                if len(text) + len(additional_text) + 1 <= 200:
                    text += " " + additional_text
                else:
                    text += " " + additional_text[:200 - len(text)]
                    break
                i += 1
            i -= 1  # Adjust index to check the next line in the next iteration

            entries.append({
                "entry_id": entry_id,
                "entry": entry,
                "text": text.strip(),
                "qid": "0",  # assuming qid needs to be determined or updated later
                "type": "0",  # assuming type needs to be determined or updated later
                "volume": volume,
                "synonyms": ""  # TODO: Later when we have descriptions "se x-word" then we can refer to the x-word entry_id
            })
        i += 1

    with open("data/entries_JSON_volume" + volume + ".json", 'w', encoding='utf-8') as json_file:
        json.dump(entries, json_file, indent=4, ensure_ascii=False)



# For debugging in vs code 
if __name__ == "__main__":
#    scraper("2")
#    text_formater("2")
#    to_json("2")
    scraper("4")
#    text_formater("4")
#    to_json("4")
