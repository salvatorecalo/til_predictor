import requests
import bs4

def get_courses():
    """
        A function that simply extract every a from 
        main page of https://tilstat.github.io/ and 
        return every course with it's link
    """
    URL: str = "https://tilstat.github.io/"
    req = requests.get(URL)
    html = bs4.BeautifulSoup(req.text, 'html.parser')
    courses = {}
    links = html.find_all('a')
    
    for link in links:
        if link.get('href').startswith("/"):
            courses[link.get("href").strip("/")] = link.get_text()
    return courses