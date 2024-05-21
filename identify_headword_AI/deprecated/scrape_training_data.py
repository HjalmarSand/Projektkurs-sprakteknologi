import re
import pandas as pd
import requests
import csv
from bs4 import BeautifulSoup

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
    blank_line_count = 0
    paragraphs = []
    paragraph = ""

    def add_paragraph(paragraph):
        # Truncate the paragraph to 200 characters
        if len(paragraph) > 200:
            paragraph = paragraph[:200]
        paragraphs.append(paragraph.strip())

    for line in lines:
        if line.strip() == '' or line.strip() == '<br>':
            blank_line_count += 1
        else:
            if blank_line_count == 1:
                # Skip the single blank line
                pass
            elif blank_line_count > 1:
                # Add the current paragraph to the list and reset the paragraph if there were multiple blank lines
                if paragraph.strip():
                    add_paragraph(paragraph)
                paragraph = ""
            # Reset the blank line count
            blank_line_count = 0
            # Add the current non-blank line to the current paragraph
            paragraph += line + ' '

    # Handle case where text ends with a paragraph without multiple blank lines
    if paragraph.strip():
        add_paragraph(paragraph)

    # Join paragraphs into a single string with double newlines between paragraphs
    return '\n\n'.join(paragraphs)


def scrapeVolumePage(page_text, text):
    start, end = page_text.find("<!-- mode=normal -->") + len("<!-- mode=normal -->"), page_text.find("<!-- NEWIMAGE2 -->")
    if start != -1 and end != -1:
        page_text = page_text[start:end]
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
            cleaned_text = soup.get_text(separator='\n')
            cleaned_text = process_text(cleaned_text)

            #cleaned_text = '\n\n'.join([clean_text(paragraph) for paragraph in cleaned_text.split('\n') if paragraph.strip()])

            # TODO: Fix so that we instead write to CSV-file
            with open("training_data.txt", 'a', encoding='utf-8') as f:
                f.write(cleaned_text)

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
            # Use BeautifulSoup to clean up the entire text
            # We clean the text and write it for each new volume so that not all progress is lost in case of a crash
            soup = BeautifulSoup(text, 'html.parser')
            cleaned_text = soup.get_text(separator='\n')
            cleaned_text = process_text(cleaned_text)

            #cleaned_text = '\n\n'.join([clean_text(paragraph) for paragraph in cleaned_text.split('\n') if paragraph.strip()])


            # TODO: Fix so that we instead write to CSV-file
            with open("training_data.txt", 'a', encoding='utf-8') as f:
                f.write(cleaned_text)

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

def process_text_to_paragraphs_single_blank_line(text):
    # Split the text by single newline to get paragraphs
    paragraphs = text.split('\n\n')
    # Strip any leading/trailing whitespace from each paragraph
    paragraphs = [paragraph.strip() for paragraph in paragraphs if paragraph.strip()]
    return paragraphs


def create_csv_with_paragraphs_and_annotations(input_file, output_file):
    # Read the input text file
    with open(input_file, 'r', encoding='utf-8') as file:
        text = file.read()

    # Process the text into paragraphs
    paragraphs = process_text_to_paragraphs_single_blank_line(text)

    # Remove every other paragraph to create a smaller dataset
    paragraphs = paragraphs[::2]

    # Create a DataFrame
    data = {
        "paragraph": paragraphs,
        "annotation": [0] * len(paragraphs)  # Empty annotations
    }
    df = pd.DataFrame(data)

    # Save the DataFrame to a CSV file
    df.to_csv(output_file, index=False)

    print(f"CSV file '{output_file}' created successfully.")

def process_paragraph(paragraph):
    # Remove all quotes from the paragraph
    corrected_paragraph = paragraph.replace('"', '')
    
    # Ensure the paragraph is properly quoted
    corrected_paragraph = '"' + corrected_paragraph + '"'
    
    return corrected_paragraph

def preprocess_csv(input_file, output_file):
    with open(input_file, 'r', encoding='utf-8') as infile, open(output_file, 'w', encoding='utf-8', newline='') as outfile:
        reader = csv.reader(infile)
        writer = csv.writer(outfile)

        for row in reader:
            if len(row) != 2:  # If there's a problem with the number of columns
                combined_row = ','.join(row)
                row = combined_row.split('",')
                if len(row) == 2:
                    row[0] = row[0] + '"'
                    row[1] = '"' + row[1]
            
            row[0] = process_paragraph(row[0])  # Process the paragraph column
            writer.writerow(row)

# Test the function with your CSV file
preprocess_csv('paragraphs_with_annotations.csv', 'processed_paragraphs_with_annotations.csv')


# TODO: Comment out to use the file
#setting to 500 makes it so that we only scrape once per volume
#scraper("2", 500)
#input_file = 'training_data.txt'
#output_file = './paragraphs_with_annotations.csv'
#create_csv_with_paragraphs_and_annotations(input_file, output_file)
preprocess_csv('paragraphs_with_annotations.csv', 'paragraphs_with_annotations.csv')