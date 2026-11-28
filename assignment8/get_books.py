import json
import os

import pandas as pd
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from webdriver_manager.core.os_manager import ChromeType, OperationSystemManager


URL = "https://books.toscrape.com/"


def build_driver():
    chrome_version = OperationSystemManager().get_browser_version_from_os(ChromeType.GOOGLE)
    if chrome_version:
        print(f"Chrome version detected by webdriver_manager: {chrome_version}")
    else:
        print("webdriver_manager could not detect Chrome; Selenium will locate the browser.")

    options = webdriver.ChromeOptions()
    options.add_argument("--headless=new")
    options.add_argument("--disable-gpu")
    options.add_argument("--window-size=1920,1080")
    return webdriver.Chrome(options=options)


def scrape_books(driver):
    # Task 3
    results = []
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
            results.append(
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

    if not results:
        raise RuntimeError("No books were found on the website.")
    return results


def main():
    driver = build_driver()
    try:
        results = scrape_books(driver)
    finally:
        driver.quit()

    # Task 3
    df = pd.DataFrame(results)
    print(df)

    # Task 4
    assignment_directory = os.path.dirname(os.path.abspath(__file__))
    csv_path = os.path.join(assignment_directory, "get_books.csv")
    json_path = os.path.join(assignment_directory, "get_books.json")

    df.to_csv(csv_path, index=False)
    with open(json_path, "w", encoding="utf-8") as json_file:
        json.dump(results, json_file, indent=4, ensure_ascii=False)

    print(f"Scraped {len(results)} books across {len(set(book['Link'] for book in results))} titles.")
    print(f"Saved CSV to {csv_path}")
    print(f"Saved JSON to {json_path}")


if __name__ == "__main__":
    main()
