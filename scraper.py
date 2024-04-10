import requests
from bs4 import BeautifulSoup


uggleupplagan_base_url = "https://runeberg.org/nfba/"
artcl_num = "0013"

START_MARKER = "<!-- mode=normal -->"
END_MARKER = "<!-- NEWIMAGE2 -->"

def get_url(base_url, artcl_num):
    return base_url + artcl_num + ".html"
    

#TODO: Currently, the parser does not preserve boldened text
def scraper():
    get_new_article = True
    while get_new_article
        url = get_url(uggleupplagan_base_url, artcl_num)

        request_response = requests.get(url)
        #TODO: Check if response from server is OK. Assume some error if faulty url is given?
        if request_response.status_code != 200:
            get_new_article = False
            #TODO: some return value here to end scraping
            return ...
        text = request_response.text

        #TODO: code for increasing article number in the format of 4 digits with leading zeros
        
        
        #HTML parsing
        soup = BeautifulSoup(text, 'html.parser')
        bold_tags = soup.find_all(['b', 'strong']) 
        for tag in bold_tags:
            tag.replace_with(f"*{b.text*"})
        parsed_text = soup.get_text(separator = '\n', strip=True)
        
        start = text.find(START_MARKER)
        end = text.find(END_MARKER)

        if start != -1 and end != -1:
            start += len(START_MARKER)
            end -= len(END_MARKER)

            parsed_text = parsed_text[start:end]
            print(parsed_text)
        else:
            print("Error in finding start and end markers")
        
    

    
    return 0