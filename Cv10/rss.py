import xml.etree.ElementTree as et
import requests

RSS_URL = "https://www.bazos.sk/rss.php?rub=de&cat=452"

def parse_advert(url):
    response = requests.get(url)
    if response.status_code != 200:
        return None

    rss = response.text
    root = et.fromstring(rss)

    advert_data = list()

    for channel in root:
        for item in channel:
            if item.tag != "item":
                continue

            title = ""
            price = ""
            link = ""
            description = ""

            for child in item:

                if child.tag == "title":
                    index = child.text.rfind(":")
                    title = child.text[0 : index]
                    price = child.text[index + 2 :]

                if child.tag == "link":
                    link = child.text

                if child.tag == "description":
                    description = child.text

            advert_data.append({
                "title": title,
                "price": price,
                "link": link,
                "description": description
            })

    return advert_data

if __name__ == "__main__":
    data = parse_advert(RSS_URL)
    for advert in data:
        print(advert)