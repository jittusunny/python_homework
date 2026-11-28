import json
import os

import pandas as pd
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


URL = "https://books.toscrape.com/"


def build_driver():
    options = webdriver.ChromeOptions()
    options.add_argument("--headless=new")
    options.add_argument("--disable-gpu")
    options.add_argument("--window-size=1920,1080")
    return webdriver.Chrome(options=options)


def scrape_books(driver):
    books = []
    visited_pages = set()
    page_url = URL

    while page_url:
        if page_url in visited_pages:
            raise RuntimeError(f"Pagination returned to an already visited page: {page_url}")
        visited_pages.add(page_url)

        driver.get(page_url)
        WebDriverWait(driver, 10).until(
            EC.presence_of_all_elements_located((By.CSS_SELECTOR, "article.product_pod"))
        )

        for book in driver.find_elements(By.CSS_SELECTOR, "article.product_pod"):
            title_link = book.find_element(By.CSS_SELECTOR, "h3 a")
            rating = book.find_element(By.CSS_SELECTOR, ".star-rating")
            books.append(
                {
                    "Title": title_link.get_attribute("title"),
                    "Price": book.find_element(By.CSS_SELECTOR, ".price_color").text.strip(),
                    "Availability": " ".join(
                        book.find_element(By.CSS_SELECTOR, ".availability").text.split()
                    ),
                    "Rating": rating.get_attribute("class").replace("star-rating", "").strip(),
                    "Link": title_link.get_attribute("href"),
                }
            )

        next_links = driver.find_elements(By.CSS_SELECTOR, "li.next a")
        page_url = next_links[0].get_attribute("href") if next_links else None

    if not books:
        raise RuntimeError("No books were found on the website.")
    return books


def main():
    driver = build_driver()
    try:
        books = scrape_books(driver)
    finally:
        driver.quit()

    assignment_directory = os.path.dirname(os.path.abspath(__file__))
    csv_path = os.path.join(assignment_directory, "get_books.csv")
    json_path = os.path.join(assignment_directory, "get_books.json")

    pd.DataFrame(books).to_csv(csv_path, index=False)
    with open(json_path, "w", encoding="utf-8") as json_file:
        json.dump(books, json_file, indent=4, ensure_ascii=False)

    print(f"Scraped {len(books)} books across {len(set(book['Link'] for book in books))} titles.")
    print(f"Saved CSV to {csv_path}")
    print(f"Saved JSON to {json_path}")


if __name__ == "__main__":
    main()
