"""Scrape quotes from quotes.toscrape.com, a site built for practice."""

import json
import time
from collections import Counter
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

START_URL = "https://quotes.toscrape.com/"
HEADERS = {"User-Agent": "InternCircle-learning-project (student scraper)"}
DELAY_SECONDS = 1

# All selectors are kept here, so they are easy to fix if the site changes.
SELECTORS = {"quote": "div.quote", "text": "span.text",
             "author": "small.author", "tag": "a.tag", "next": "li.next a"}


# Turn one page of HTML into a list of quotes and the next page's URL.
def parse_page(html, url):
    soup = BeautifulSoup(html, "html.parser")
    quotes = []
    for block in soup.select(SELECTORS["quote"]):
        text = block.select_one(SELECTORS["text"])
        author = block.select_one(SELECTORS["author"])
        if text is None or author is None:
            continue  # skip incomplete entries
        quotes.append({
            "text": text.get_text(strip=True),
            "author": author.get_text(strip=True),
            "tags": [t.get_text(strip=True) for t in block.select(SELECTORS["tag"])],
        })
    link = soup.select_one(SELECTORS["next"])
    return quotes, urljoin(url, link["href"]) if link else None


# Follow the Next links; keep what was collected if a request fails.
def scrape():
    url, quotes = START_URL, []
    while url:
        try:
            response = requests.get(url, headers=HEADERS, timeout=10)
            response.raise_for_status()
        except requests.exceptions.RequestException as error:
            print(f"Request failed: {error}")
            break
        response.encoding = "utf-8"
        found, url = parse_page(response.text, url)
        quotes.extend(found)
        print(f"Collected {len(quotes)} quotes...")
        if url:
            time.sleep(DELAY_SECONDS)
    return quotes


def save(quotes):
    with open("quotes.json", "w", encoding="utf-8") as f:
        json.dump(quotes, f, indent=2, ensure_ascii=False)
    with open("quotes.txt", "w", encoding="utf-8") as f:
        for number, q in enumerate(quotes, 1):
            f.write(f"{number}. {q['text']}\n   - {q['author']}"
                    f" [{', '.join(q['tags'])}]\n\n")


def report(quotes):
    print(f"\nNumber of quotes: {len(quotes)}")
    author, count = Counter(q["author"] for q in quotes).most_common(1)[0]
    print(f"Most quoted author: {author} ({count})")
    tags = Counter(tag for q in quotes for tag in q["tags"])
    if tags:
        tag, count = tags.most_common(1)[0]
        print(f"Most common tag: {tag} ({count})")


def main():
    quotes = scrape()
    if not quotes:
        print("No quotes collected; no files written.")
        return
    save(quotes)
    report(quotes)


if __name__ == "__main__":
    main()
