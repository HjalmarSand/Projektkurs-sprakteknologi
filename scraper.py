import requests
import re
from bs4 import BeautifulSoup
import argparse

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
    return ...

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
    with open("scraped_volume" + volume + ".txt", 'w', encoding='utf-8') as f:
        f.write(cleaned_text)

    return cleaned_text

