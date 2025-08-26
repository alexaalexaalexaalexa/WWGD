# scraper-python.py
# To run this script, paste `python scraper-python.py` in the terminal

import requests
from bs4 import BeautifulSoup
import random


def scrape():
    
    url = 'https://over-the-garden-wall.fandom.com/wiki/Transcript'
    response = requests.get(url)
    soup = BeautifulSoup(response.text, 'html.parser')
    greglines = []
    for i, tag in enumerate(soup.select('p'), start=1):
        line = tag.get_text(strip=True)
        if line.startswith("Greg"):
            greglines.append(line)
            
    greglinechoice = random.randint(0, len(greglines)-1)
    gregline = greglines[greglinechoice]
    greglines.remove(greglines[greglinechoice])
    return gregline
       
if __name__ == '__main__':
    keepgoing = True
    while(keepgoing == True):
        userinput = input("You: ")
        if userinput.lower() == "bye greg!":
            keepgoing = False
        else:
            print(scrape())
        
    




