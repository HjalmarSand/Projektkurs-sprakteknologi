import requests
import re
import json
from bs4 import BeautifulSoup

# Setup
base_url = "https://runeberg.org/nfba/"
regex_pattern = r'^<br><b>(.*?)</b>'


def get_url(base_url, artcl_num):
    return f"{base_url}{artcl_num}.html"

def scrapeVolume2Page(page_text, all_text, artcl_num):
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

def scrapeVolume4Page(page_text, all_text, artcl_num):
    with open("test.txt", 'a', encoding='utf-8') as output_file:
            output_file.write(page_text)

    exit()

    return 0

def scraper(volume):
    if volume == "2":
        artcl_num = "0013"
    elif volume == "4":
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
        start, end = text.find("<!-- mode=normal -->"), text.find("<!-- NEWIMAGE2 -->")
        if start != -1 and end != -1:
            text = text[start:end]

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


