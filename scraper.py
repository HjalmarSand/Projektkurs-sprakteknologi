import requests
from bs4 import BeautifulSoup


uggleupplagan_base_url = "https://runeberg.org/nfba/"
artcl_num = "0013"

START_MARKER = "<!-- mode=normal -->"
END_MARKER = "<!-- NEWIMAGE2 -->"

acceptable_tags = {'b'} #'i', 'em', 'strong' also?
tag_replace_string = {'b':"entry:"}

def get_url(base_url, artcl_num):
    return base_url + artcl_num + ".html"
    

#TODO: Currently, the parser does not preserve boldened text
def scraper():
    global artcl_num
    with open("html.txt", 'a', encoding='utf-8') as f:
        get_new_article = True
        while get_new_article:
            url = get_url(uggleupplagan_base_url, artcl_num)

            request_response = requests.get(url)
            #Check if response from server is OK. Assume some error if faulty url is given?
            if request_response.status_code != 200:
                get_new_article = False
                #TODO: some return value here to end scraping
                return ...
            text = request_response.text

            #code for increasing article number in the format of 4 digits with leading zeros
            artcl_num = str(int(artcl_num) + 1).zfill(4)
            print(artcl_num)

            start = text.find(START_MARKER)
            end = text.find(END_MARKER)
            if start != -1 and end != -1:            
                text = text[start:end]
            else:
                print("Error in finding start and end markers")

            
            #HTML parsing
            soup = BeautifulSoup(text, 'html.parser')
            elements = soup.find_all(True) 
            for tag in elements:
                if tag.name not in acceptable_tags:
                    tag.decompose()
                else:
                    tag.replace_with(tag_replace_string[tag.name] + tag.text)
            parsed_text = soup.get_text(separator = '\n')
            
            
            f.write(parsed_text)
            print("gets here")
        
    return 0

scraper()