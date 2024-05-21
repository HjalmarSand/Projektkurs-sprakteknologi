import re
from bs4 import BeautifulSoup
import pandas as pd
import requests
import csv

from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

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

def process_text(text):
    lines = text.split('\n')
    result = []
    i = 0

    while i < len(lines):
        if lines[i].strip() == '<br>':
            if i + 1 < len(lines) and i + 2 < len(lines):
                result.append(lines[i + 1].strip())
                result.append(lines[i + 2].strip())
                i += 3  # Move past the collected lines
            else:
                break
        else:
            i += 1

    return '\n'.join(result)

def scrapeVolumePage(page_text, text):
    start, end = page_text.find("<!-- mode=normal -->") + len("<!-- mode=normal -->"), page_text.find("<!-- NEWIMAGE2 -->")
    if start != -1 and end != -1:
        page_text = "<br>" + page_text[start:end]
        # TODO: Maybe comment back in again
        #page_text = clean_text(page_text)
        page_text = process_text(page_text)
        text += "\n" + page_text
        
    return text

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

def scraper(volume, step_size):
    with open("training_data.txt", 'w', encoding='utf-8') as f:
            f.write("")

    volume_unicode_letter = 'a'
    if volume == "2":
        letter_before_volume = 'b'
        base_url = "https://runeberg.org/nf" + letter_before_volume + volume_unicode_letter + "/"
        artcl_num = "0020"
    elif volume == "4":
        letter_before_volume = 'f'
        base_url = "https://runeberg.org/nf" + letter_before_volume + volume_unicode_letter + "/"
        artcl_num = "0020"

    session = requests_retry_session()

    text = ""

    sub_volume = "1"

    while True:
        url = get_url(base_url, artcl_num)
        response = session.get(url)

        if response.status_code != 200:
            soup = BeautifulSoup(text, 'html.parser')
            
            # Remove all bold tags but keep their content
            for b in soup.find_all('b'):
                b.unwrap()
            
            # Convert soup back to string and replace <br/> with <br>
            text = str(soup).replace('<br/>', '<br>')

            with open("training_data.txt", 'a', encoding='utf-8') as f:
                f.write(text)

            print("Sub volume " + sub_volume + " scraped")
            sub_volume = str(int(sub_volume) + 1)

            text = ""

            if volume == "2":
                if letter_before_volume == 'c' and volume_unicode_letter == 'r':
                    break

                artcl_num = "0020"
                if volume_unicode_letter == 't': # for some reason the volume 4 goes from a to t and then switches the 2nd last letter in the base url
                    volume_unicode_letter = 'a'
                    letter_before_volume = 'c'
                else:
                    volume_unicode_letter = chr(ord(volume_unicode_letter) + 1)
            else:
                # if we have previously reached the last volume for the 4th edition we break
                if letter_before_volume == 'g' and volume_unicode_letter == 'b':
                    break

                artcl_num = "0020"
                if volume_unicode_letter == 't': # for some reason the volume 4 goes from a to t and then switches the 2nd last letter in the base url
                    letter_before_volume = 'g'
                    volume_unicode_letter = 'a'
                else:
                    volume_unicode_letter = chr(ord(volume_unicode_letter) + 1)

            base_url = "https://runeberg.org/nf" + letter_before_volume + volume_unicode_letter + "/"
            url = get_url(base_url, artcl_num)
            response = session.get(url) # Use the retry session to handle failed requests
            
            #break  # Exit loop if failed request

        text = scrapeVolumePage(response.text, text)
        #else:
        #    all_text = scrapeVolume4Page(text, all_text, artcl_num, sub_volume_num)
            
        if int(artcl_num) >= int("0500"):
            soup = BeautifulSoup(text, 'html.parser')
    
            # Remove all bold tags but keep their content
            for b in soup.find_all('b'):
                b.unwrap()
                
            # Convert soup back to string and replace <br/> with <br>
            text = str(soup).replace('<br/>', '<br>')

            with open("training_data.txt", 'a', encoding='utf-8') as f:
                f.write(text)

            print("Sub volume " + sub_volume + " scraped")
            sub_volume = str(int(sub_volume) + 1)
            
            text = ""

            if volume == "2":
                if letter_before_volume == 'c' and volume_unicode_letter == 'r':
                    break

                artcl_num = "0020"
                if volume_unicode_letter == 't': # for some reason the volume 4 goes from a to t and then switches the 2nd last letter in the base url
                    volume_unicode_letter = 'a'
                    letter_before_volume = 'c'
                else:
                    volume_unicode_letter = chr(ord(volume_unicode_letter) + 1)
            else:
                # if we have previously reached the last volume for the 4th edition we break
                if letter_before_volume == 'g' and volume_unicode_letter == 'b':
                    break

                artcl_num = "0020"
                if volume_unicode_letter == 't': # for some reason the volume 4 goes from a to t and then switches the 2nd last letter in the base url
                    letter_before_volume = 'g'
                    volume_unicode_letter = 'a'
                else:
                    volume_unicode_letter = chr(ord(volume_unicode_letter) + 1)

            base_url = "https://runeberg.org/nf" + letter_before_volume + volume_unicode_letter + "/"
        else:
            # Increment article number
            print(artcl_num + " scraped")
            artcl_num = str(int(artcl_num) + step_size).zfill(4)


def create_csv_from_text(input_file, output_csv):
    with open(input_file, 'r', encoding='utf-8') as infile:
        input_text = infile.read()
    
    # Split the input text into lines
    lines = input_text.split('\n')
    
    # Open the output CSV file
    with open(output_csv, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.writer(csvfile)
        
        # Write header
        writer.writerow(['line', 'number'])
        
        # Write each line with a corresponding 0
        for line in lines:
            if line.strip():  # Skip empty lines
                writer.writerow([line.strip(), 0])

def copy_over_anotation(input_csv, output_csv):
    # Load the first CSV file with annotated data
    annotated_df = pd.read_csv(input_csv)

    # Load the second CSV file with numbers to be replaced
    to_be_updated_df = pd.read_csv(output_csv)

    # Ensure both DataFrames have the same structure and column names
    annotated_df.columns = ['line', 'number']
    to_be_updated_df.columns = ['line', 'number']

    # Replace the second column in the second DataFrame with the second column from the first DataFrame
    to_be_updated_df['number'] = annotated_df['number'].astype(int)

    print(annotated_df['number'].astype(int))

    # Save the updated DataFrame to a new CSV file
    to_be_updated_df.to_csv(output_csv, index=False)

# Example usage
#scraper("2", 500)
#create_csv_from_text("training_data.txt", "uncleaned_paragraphs_with_annotations.csv")
copy_over_anotation("paragraphs_with_annotations.csv", "uncleaned_paragraphs_with_annotations.csv")


