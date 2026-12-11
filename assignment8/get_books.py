import json
import time
from pathlib import Path

import pandas as pd
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from webdriver_manager.chrome import ChromeDriverManager

URL = "https://books.toscrape.com/"
PAUSE_SECONDS = 1  # be polite to the server between page loads

driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()))
driver.get(URL)

# One dict per book will be appended to this list.
results = []

page = 1
while True:
    # Each book listing is an <article class="product_pod"> element.
    books = driver.find_elements(By.CSS_SELECTOR, "article.product_pod")
    print(f"Page {page}: found {len(books)} book listings")

    for book in books:
        # The visible text may be truncated, so read the full title from the link's title attribute.
        title = book.find_element(By.CSS_SELECTOR, "h3 a").get_attribute("title")
        # Element for price
        price = book.find_element(By.CSS_SELECTOR, "p.price_color").text
        # The rating is in the class, e.g. "star-rating Three"; the last word is the rating.
        rating_class = book.find_element(By.CSS_SELECTOR, "p.star-rating").get_attribute("class")
        rating = rating_class.split()[-1]

        results.append({"Title": title, "Price": price, "Rating": rating})

    # The "next" button is <li class="next"><a href="page-N.html">. It is absent on the last page.
    next_links = driver.find_elements(By.CSS_SELECTOR, "li.next a")
    if not next_links:
        break

    time.sleep(PAUSE_SECONDS)
    next_links[0].click()
    page += 1

driver.quit()

df = pd.DataFrame(results)
print(df)

# Write the DataFrame to get_books.csv in the same folder as this script.
csv_path = Path(__file__).resolve().parent / "get_books.csv"
df.to_csv(csv_path, index=False)
print(f"Saved {len(df)} rows to {csv_path}")

# Write the results list to get_books.json in the same folder as this script.
json_path = Path(__file__).resolve().parent / "get_books.json"
with open(json_path, "w", encoding="utf-8") as json_file:
    json.dump(results, json_file, indent=2, ensure_ascii=False)
print(f"Saved {len(results)} books to {json_path}")
