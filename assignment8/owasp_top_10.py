# Task 6: Scraping structured data
import csv
from selenium import webdriver
from selenium.webdriver.chrome.service import Service as ChromeService
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
from selenium.common.exceptions import NoSuchElementException

driver = webdriver.Chrome(service=ChromeService(ChromeDriverManager().install()))

top_10 = []

try:
    # The project page (owasp.org/www-project-top-ten/) now only links to the list,
    # so this loads the current Top 10 page where the list itself is.
    driver.get("https://owasp.org/Top10/2025/")

    # Start at the heading above the list, then go over to the list that follows it
    list_heading = driver.find_element(By.CSS_SELECTOR, '[id="top-102025-list"]')
    top_10_list = list_heading.find_element(By.XPATH, "following-sibling::ol")
    link_elements = top_10_list.find_elements(By.CSS_SELECTOR, "li a")

    for link in link_elements:
        title = link.text.strip()
        href = link.get_attribute("href")
        if title and href:
            top_10.append({"title": title, "href": href})

except NoSuchElementException:
    print("The Top 10 list was not found.")
finally:
    driver.quit()

print(top_10)
print("Items found:", len(top_10))  # should be 10

with open("owasp_top_10.csv", "w", newline="") as file:
    writer = csv.writer(file)
    writer.writerow(["title", "href"])
    for item in top_10:
        writer.writerow([item["title"], item["href"]])
