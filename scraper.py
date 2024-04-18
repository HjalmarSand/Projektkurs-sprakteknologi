import requests
import re
from bs4 import BeautifulSoup

# Setup
uggleupplagan_base_url = "https://runeberg.org/nfba/"
regex_pattern = r'^<br><b>([A-Z]\w*)</b>'

def get_url(base_url, artcl_num):
    return f"{base_url}{artcl_num}.html"

def scraper():
    artcl_num = "0013"
    all_text = ""  # Store all text to process at the end
    entry_on_page = 0

    while True:
        url = get_url(uggleupplagan_base_url, artcl_num)
        response = requests.get(url)

        if response.status_code != 200:
            break  # Exit loop if failed request

        text = response.text
        # Extract specific part
        start, end = text.find("<!-- mode=normal -->"), text.find("<!-- NEWIMAGE2 -->")
        if start != -1 and end != -1:
            text = text[start:end]

        # Process each line
        for line in text.splitlines():
            matches_in_line = list(re.finditer(regex_pattern, line))
            if matches_in_line:
                for match in matches_in_line:
                    matched_text = match.group(1)
                    modified_line = re.sub(regex_pattern, f"entry: {matched_text} {artcl_num} {entry_on_page}", line)
                    entry_on_page += 1
                    all_text += modified_line + '\n'
            else:
                all_text += line + '\n'

        #TODO: Remove this temp code 
        if artcl_num == "0015":
            break
            

        # Increment article number
        artcl_num = str(int(artcl_num) + 1).zfill(4)
        print(artcl_num)

    # Use BeautifulSoup to clean up the entire text
    soup = BeautifulSoup(all_text, 'html.parser')
    cleaned_text = soup.get_text(separator='\n')

    # Write the cleaned text to a file
    with open("clean_html.txt", 'w', encoding='utf-8') as f:
        f.write(cleaned_text)

    return 0

scraper()