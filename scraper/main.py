import json
from client import ScraperClient, BASE
from pathlib import Path
from crawler import crawl, extract_categories_link
from parser import parse_product_page
from images import download_images
from logger import get_logger

BASE_DIR = Path(__file__).resolve().parent
RESULTS = BASE_DIR.parent / "scraper-results"

CATEGORIES_FILE = RESULTS / "categories.json"
PRODUCTS_URLS_FILE = RESULTS / "products_urls.json"
PRODUCTS_FILE = RESULTS / "products.json"
logger = get_logger("scraper.main")

def dump_categories(client: ScraperClient) -> list[dict[str, str]]:
    if CATEGORIES_FILE.exists():
        try:
            with open(CATEGORIES_FILE, "r", encoding="utf-8") as file:
                categories = json.load(file)
                logger.info("loaded %d categories from %s", len(categories), CATEGORIES_FILE)
            return categories
        except json.JSONDecodeError:
            logger.error("error reading %s", CATEGORIES_FILE)

    html = client.get(BASE)
    categories = extract_categories_link(html)

    with open(CATEGORIES_FILE, "w", encoding="utf-8") as file:
        json.dump(categories, file, ensure_ascii=False, indent=4)
    return categories

def dump_products_urls(client: ScraperClient, categories: list[dict[str, str]], max_pages: int = 100) -> list[str]:
    products_urls = []
    done= []
    if PRODUCTS_URLS_FILE.exists():
        try: 
            with open(PRODUCTS_URLS_FILE, "r", encoding="utf-8") as file:
                data = json.load(file)
                done = data.get("done", [])
                products_urls = data.get("urls", [])
            logger.info("loaded %d products urls from %d categories", len(products_urls), len(done))
        except json.JSONDecodeError:
            logger.error("error reading %s", PRODUCTS_URLS_FILE)

    try:
        for category in categories:
            category_url = category["url"]

            if category_url in done:
                continue 

            logger.info("now crawling: %s", category["title"])
            products = crawl(client, category_url, max_pages)

            for product in products:
                if product not in products_urls:
                    products_urls.append(product)

            done.append(category_url) 

            with open(PRODUCTS_URLS_FILE, "w", encoding="utf-8") as file:
                json.dump({"done": done, "urls": products_urls}, file, ensure_ascii=False, indent=4)

    except KeyboardInterrupt:
        logger.warning("saving done categories")
        with open(PRODUCTS_URLS_FILE, "w", encoding="utf-8") as file:
            json.dump({"done": done, "urls": products_urls}, file, ensure_ascii=False, indent=4)
            raise 

    return products_urls

def dump_products(client: ScraperClient, products_urls: list[str], download_new: bool) -> list[dict]:
    products = []

    if PRODUCTS_FILE.exists():
        try:
            with open(PRODUCTS_FILE, "r", encoding="utf-8") as file:
                products = json.load(file)
                logger.info("loaded %d products", len(products))
        except json.JSONDecodeError:
            logger.error("error reading %s", PRODUCTS_FILE)

    done_urls = {product["url"] for product in products}

    try:
        for url in products_urls:

            if url in done_urls:
                continue

            if not download_new:
                return products

            logger.info("parsing %s", url)
            try:
                html = client.get(url)
                product = parse_product_page(html, url)

                products.append(product.model_dump())
                done_urls.add(url)

                with open(PRODUCTS_FILE, "w", encoding="utf-8") as file:
                    json.dump(products, file, ensure_ascii=False, indent=4)

            except Exception as e:
                logger.error("Rejected product %s: %s", url, e)

    except KeyboardInterrupt:
        logger.warning("saving products")
        with open(PRODUCTS_FILE, "w", encoding="utf-8") as file:
            json.dump(products, file, ensure_ascii=False, indent=4)
            raise
        
    return products

def main():
    RESULTS.mkdir(parents=True, exist_ok=True)
    client = ScraperClient(delay=0.5)
    try:
        categories = dump_categories(client)
        products_urls = dump_products_urls(client, categories)
        products = dump_products(client, products_urls,download_new=True) #flag to ignore products without producer
        logger.info("dumped %d products to %s", len(products), PRODUCTS_FILE)

        download_images(products, client)

    except KeyboardInterrupt:
        logger.warning("Process interrupted by user.")
    

if __name__ == "__main__":
    main()