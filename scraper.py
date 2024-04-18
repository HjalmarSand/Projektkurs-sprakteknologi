import requests
import re
import json
from bs4 import BeautifulSoup

def get_url(base_url, artcl_num):
    return f"{base_url}{artcl_num}.html"

def scrapeVolume2Page(page_text, all_text, artcl_num):
    regex_pattern = r'^<br><b>(.*?)</b>'
    start, end = page_text.find("<!-- mode=normal -->"), page_text.find("<!-- NEWIMAGE2 -->")
    if start != -1 and end != -1:
        page_text = page_text[start:end]

    entry_on_page = 0
    for line in page_text.splitlines():
            matches_in_line = list(re.finditer(regex_pattern, line))
            if matches_in_line:
                for match in matches_in_line:
                    matched_text = match.group(1)
                    modified_line = re.sub(regex_pattern, f"entry: {matched_text} {artcl_num}_{entry_on_page}", line)
                    entry_on_page += 1
                    all_text += modified_line + '\n'
            else:
                all_text += line + '\n'
    return all_text

def get_entries_from_index_on_page_volume_4(page_text):
    regex_pattern = r'\-\s*([^,]+)'
    record_words = False
    entries_on_page = []

    for line in page_text.splitlines():
        # Finding entry words from page indexer if index line found
        if record_words:
            if line.startswith(" - "):
                match = re.search(regex_pattern, line)
                if match:
                    entries_on_page.append(match.group(1).strip())
            else:
                # Here we must have found all the entries on this page
                return entries_on_page

        # Finding the index line, preparing for entry extraction
        if line.startswith("- <b>On this page / på denna sida</b>"):
            record_words = True

def scrapeVolume4Page(page_text, all_text, artcl_num):
    entries_on_page = get_entries_from_index_on_page_volume_4(page_text)
    entry_on_page = 0

    start, end = page_text.find("<!-- mode=normal -->") + len("<!-- mode=normal -->"), page_text.find("<!-- NEWIMAGE2 -->")
    if start != -1 and end != -1:
        page_text = "<br>" + page_text[start:end]

    for line in page_text.splitlines():
        # TODO: Remove, only for debugging
        entry_we_look_for = (entries_on_page[entry_on_page],entries_on_page[entry_on_page + 1])

        # TODO: I just realized that in the indexes they dont repeat the entry word if they have several descriptions for it
        # This means that I need to expect that each entry word can appear multiple times
        # A pattern I should look for is expecting all multiples of entry words to follow eachother
        # So I should look for the current entry word and the next one in each line. I could also just check to see if 
        # any of the entry words begin on a line, but maybe performance would be too poor?

        # TODO: Sometimes there are issues with the index having for example a.a. while the entry word is ä.ä. 
        # I will naively assume that this is only a problem with letters that have dots on them, and process a word without dots
        # to find a match 
        for i in range(entry_on_page,entry_on_page + 2):
            if line.startswith("<br>" + entries_on_page[i] + " ") or line.startswith("<br>" + entries_on_page[i] + ","):
                modified_line = re.sub("<br>" + entries_on_page[i], f"entry: {entries_on_page[i]} {artcl_num}_{i}", line)
                all_text += modified_line + '\n'

                # We need this because if we have found an entry matching with the next entry word, we need to increment the entry_on_page
                if i == entry_on_page + 1:
                    entry_on_page += 1
            else:
                all_text += line + '\n'
        
    return all_text

def scraper(volume):
    if volume == "2":
        base_url = "https://runeberg.org/nfba/"
        artcl_num = "0013"
    elif volume == "4":
        base_url = "https://runeberg.org/nffa/"
        artcl_num = "0011"
    else:
        print("Invalid volume number. Please enter either '2' or '4'.")
        return 1

    all_text = ""  # Store all text to process at the end
    while True:
        url = get_url(base_url, artcl_num)
        response = requests.get(url)

        if response.status_code != 200:
            break  # Exit loop if failed request

        text = response.text
        # Extract specific part

        # Process each line
        if volume == "2":
            all_text = scrapeVolume2Page(text, all_text, artcl_num)
        else:
            all_text = scrapeVolume4Page(text, all_text, artcl_num)
            

        # Increment article number
        artcl_num = str(int(artcl_num) + 1).zfill(4)
        print(artcl_num)

         #TODO: Remove this temp code 
        if artcl_num == "0015":
            break

    # Use BeautifulSoup to clean up the entire text
    soup = BeautifulSoup(all_text, 'html.parser')
    cleaned_text = soup.get_text(separator='\n')

    # Write the cleaned text to a file
    with open("data/scraped_volume" + volume + ".txt", 'w', encoding='utf-8') as f:
        f.write(cleaned_text)

    return cleaned_text

def text_formater(volume):
    with open("data/scraped_volume" + volume + ".txt", 'r', encoding='utf-8') as file:
        # Initialize an empty list to hold processed lines
        processed_lines = []
        newline_count = 0
        entry_index_on_page = 0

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

def to_json(volume):
    entries = {}

    with open("data/scraped_formated_volume"  + volume + ".txt", 'r', encoding='utf-8') as file:
        lines = file.readlines()

    i = 0
    while i < len(lines):
        line = lines[i].strip()
        if line.startswith("entry:"):
            words = line.split()
            entry = words[1]
            entry_id = words[2]
            
            if entry not in entries:
                text = entry + ' ' + ' '.join(words[3:])
                i += 1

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
                
                entries[entry] = {
                    "entry_id": entry_id,
                    "entry": entry,
                    "text": text,
                    "qid": "0",  # assuming qid needs to be determined or updated later
                    "type": "0"  # assuming type needs to be determined or updated later
                }
        i += 1

    with open("data/entries_JSON_volume" + volume + ".json", 'w', encoding='utf-8') as json_file:
        json.dump(entries, json_file, indent=4, ensure_ascii=False)


scraper("4")