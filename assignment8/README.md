# Assignment 8: Introduction to Web Scraping

## Task 1 — Respectful site selection

The Durham County Library website disallows crawling (`User-agent: *`, `Disallow: /`), so it is not scraped. The assignment has been updated to use [Books to Scrape](https://books.toscrape.com/), a demo website built for scraping practice.

## Task 2 — DOM/selector notes

Each book is in an `article.product_pod` element. The scraper reads the title and link from `h3 a`, price from `.price_color`, availability from `.availability`, and rating from `.star-rating`. The `li.next a` link is followed until there are no more pages.

## Tasks 3–4 — Scrape books

`get_books.py` visits the paginated catalog, prints a DataFrame, and saves each book's title, price, availability, rating, and link to `get_books.csv` and `get_books.json`. It uses `webdriver_manager` to report the detected Chrome version and Selenium Manager to select the driver; the latter avoids the ChromeDriver startup error previously encountered on this computer.

## Task 5 — Wikipedia robots.txt

See `ethical_scraping.txt`.

## Task 6 — OWASP

See `owasp_top_10.py`. The script uses XPath to find the ten vulnerability links on the OWASP 2021 Top Ten page and writes `owasp_top_10.csv`.

## Running

```bash
cd python_homework
python -m pip install selenium webdriver-manager pandas
python assignment8/owasp_top_10.py
python assignment8/get_books.py
```