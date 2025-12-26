import requests
from bs4 import BeautifulSoup

URL = "https://www.cbr.ru/currency_base/daily/"

def get_currency_rates():
    resp = requests.get(URL)
    soup = BeautifulSoup(resp.text, "html.parser")
    
    table = soup.find("table", {"class": "data"})
    rates = {}
    
    for row in table.find_all("tr")[1:]:
        cols = row.find_all("td")
        if len(cols) >= 5:
            char_code = cols[1].text.strip()
            nominal = int(cols[2].text.strip())
            value = float(cols[4].text.strip().replace(",", "."))
            rates[char_code] = value / nominal
    
    return rates
