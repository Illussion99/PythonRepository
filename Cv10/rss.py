import xml.etree.ElementTree as et
import requests
import tkinter as tk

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
            image = ""

            for child in item:

                if child.tag == "title":
                    index = child.text.rfind(":")
                    title = child.text[0 : index]
                    price = child.text[index + 2 :]

                if child.tag == "link":
                    link = child.text

                if child.tag == "description":
                    index = child.text.rfind(">")
                    description = child.text[index + 1 :]
                    image = child.text[:index].split('"')[1]

            advert_data.append({
                "title": title,
                "price": price,
                "link": link,
                "image": image,
                "description": description
            })

    return advert_data

#need to show the data in a GUI window

def button_click(url, text_area):

    text_area.delete(1.0, tk.END)

    adlist = parse_advert(url)
    for ad in adlist:
        text_area.insert(tk.END, f"Title: {ad['title']}\n")
        text_area.insert(tk.END, f"Price: {ad['price']}\n")
        text_area.insert(tk.END, f"Link: {ad['link']}\n")
        text_area.insert(tk.END, f"Image: {ad['image']}\n")
        text_area.insert(tk.END, f"Description: {ad['description']}\n\n")

def show_gui():
    window = tk.Tk()

    window.title("RSS Ads")
    window.geometry("600x600")
    window.geometry("+500+100")
    window.resizable(False, False)

    label_field = tk.Label(window, text="Enter RSS URL:")
    label_field.grid(row=0, column=0, stick="w", padx=10, pady=5)

    text_field = tk.Entry(window, width=50)
    text_field.insert(0, RSS_URL)
    text_field.grid(row=1, column=0, stick="w", padx=10)

    # text are with a scroll wheel
    text_area = tk.Text(window, width=72, height=30)
    text_area.grid(row=2, column=0, columnspan=2, padx=10, pady=10)

    button = tk.Button(window, text="Parse AD", 
                       command=lambda: button_click(text_field.get(), text_area))
    button.config(width=10, height=3)
    button.grid(row=1, column=1, columnspan=1, stick="w", padx=10)

    window.mainloop()

if __name__ == "__main__":
    #data = parse_advert(RSS_URL)
    #for advert in data:
    #    print(advert)
    show_gui()