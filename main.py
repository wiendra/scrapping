import requests
from bs4 import BeautifulSoup
import json

BASE_URL = "https://www.detik.com/search/searchall?query={query}&page={page}"

def fetch_page(url, retries=3, sleep=2):
    for attempt in range(1, retries + 1):
        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            return response.text
        except requests.exceptions.RequestException as e:
            print(f"[Attempt {attempt}] Error fetching {url}: {e}")
            if attempt < retries:
                print(f"Retrying in {sleep} seconds...")
                time.sleep(sleep)
            else:
                print("Max retries reached. Skipping this page.")
    return None

def parse_article(article):
    title_tag = article.find('h2')
    title = title_tag.get_text(strip=True) if title_tag else "No title found"

    link_tag = article.find('a', class_='media__link')
    link = link_tag['href'] if link_tag else "No link found"

    image_tag = article.find('div', class_='media__image')
    if image_tag:
        image_tag = image_tag.find('a', class_='media__link').find('img', src=True)
        if image_tag:
            image = image_tag['src']
        else:
            image = "No image found"
    else:
        image = "No image found"

    body_tag = article.find('div', class_='media__desc')
    body = body_tag.get_text(strip=True) if body_tag else "No body text found"

    pub_span = article.find('div', class_='media__date')
    if pub_span:
        span = pub_span.find('span', title=True)
        published = span['title'] if span else "No publication time found"
    else:
        published = "No publication time found"

    return {
        "title": title,
        "link": link,
        "image": image,
        "body": body,
        "published": published
    }

def parse_page(html):
    if not html:
        return []

    soup = BeautifulSoup(html, 'html.parser')
    articles = [parse_article(article) for article in soup.find_all('article')]
    return articles

def scrape_detik(query, max_pages=3):
    results = []
    for page in range(1, max_pages + 1):
        url = BASE_URL.format(query=query, page=page)
        html = fetch_page(url)
        if not html:
            break
        articles = parse_page(html)
        if not articles:
            break
        results.extend(articles)
    return results

def main():
    search_query = input("Masukkan query: ").strip()
    data = scrape_detik(search_query)

    print(json.dumps(data, ensure_ascii=False, indent=4))

if __name__ == "__main__":
    main()
