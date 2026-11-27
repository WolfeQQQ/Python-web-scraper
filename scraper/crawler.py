from urllib.parse import urljoin
from bs4 import BeautifulSoup
from client import ScraperClient, BASE
from logger import get_logger

logger = get_logger("scraper.crawler")
def extract_categories_link(html: str) -> list[dict[str, str]]:
    #extracts categories links from main page
    soup = BeautifulSoup(html, "html.parser")
    categories: list[dict[str, str]] = []

    for a in soup.select("a.im-menu-v6__root-link[data-category-id]"):
        href = a.get("href")
        title = a.get("title")
        if href:
            url = urljoin(BASE, href)
            if url not in [category["url"] for category in categories]:
                categories.append({"title": title, "url": url})
        else:
            continue
    return categories


def extract_products_link(html: str) -> list[str]:
    # extracts products links from category page
    soup = BeautifulSoup(html, "html.parser")
    links = []
    for a in soup.select("product-link a"):
        href = a.get("href")
        if href:
            url = urljoin(BASE, href)
            if url not in links:
                links.append(url)
        else:
            continue
    return links

def crawl(client: ScraperClient, category: str, max_pages: int = 100) -> list[str]:
    # crawls all pages in category
    products  = []
    for p in range(1, max_pages + 1):
        page = f"{category}/{p}"
        logger.info("page %d - category %s", p, category)

        try:
            html = client.get(page)
            links = extract_products_link(html)

            if not links:
                logger.info("%s - ended at page %d", category, p - 1)
                break

            new = [link for link in links if link not in products]
            if not new:
                logger.info("%s - ended at page %d", category, p - 1)
                break
            products.extend(links)

        except Exception as e:
            logger.error("Error fetching page %d (%s): %s", p, category, e)
            break
    return products

#only here to test the crawler
if __name__ == "__main__":
    client = ScraperClient(delay=0.5)
    
    links = extract_categories_link(client.get(BASE))
    print(f"found {len(links)} categories: {links}")

    with open("categories.txt", "w", encoding="utf-8") as f:
        for link in links:
            f.write(link + "\n")

    for category in links:
        products = crawl(client, category, 100) 
        print(f"found {len(products)} products in category {category}: {products}")


            