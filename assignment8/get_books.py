# Task 1: Check robots.txt
# I checked https://books.toscrape.com/robots.txt and it returns a 404 (Not Found).
# No robots.txt means the site has no posted scraping restrictions, so scraping it is allowed.
# By contrast, the Durham County Library site's robots.txt disallows everything
# ("User-agent: *" / "Disallow: /"), which is why the assignment moved to Books to Scrape.


# # Task 3: Write a program to extract this data
import json
import pandas as pd
from selenium import webdriver
from selenium.webdriver.chrome.service import Service as ChromeService
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By

driver = webdriver.Chrome(service=ChromeService(ChromeDriverManager().install()))

results = []

try:
    driver.get("https://books.toscrape.com/")

    # Find all the book listings (tag + class from Task 2)
    books = driver.find_elements(By.CSS_SELECTOR, "article.product_pod")  
    print("Books found:", len(books))  # should be 20

    for book in books:
        # Title - full title from the title attribute of the link inside the heading
        title = book.find_element(By.CSS_SELECTOR, "h3 a").get_attribute("title") 

        # Price - the text of the price element
        price = book.find_element(By.CSS_SELECTOR, "p.price_color").text

        # Rating - get the class attribute, then pull out the rating word
        rating_class = book.find_element(By.CSS_SELECTOR, "p.star-rating").get_attribute("class")
        rating = rating_class.split()[1]  # The second class is the rating (e.g., "One", "Two", etc.)

        results.append({"Title": title, "Price": price, "Rating": rating})

except Exception as e:
    print(f"Exception: {type(e).__name__} {e}")
finally:
    driver.quit()

df = pd.DataFrame(results)
print(df)

# Task 4: Write out the data
df.to_csv("get_books.csv", index=False)

with open("get_books.json", "w") as json_file:
    json.dump(results, json_file, indent=4)
