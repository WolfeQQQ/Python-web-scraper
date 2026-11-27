import json
import re 
from typing import Dict, List, Tuple
from bs4 import BeautifulSoup
from model import Product

def _extract_images(soup: BeautifulSoup) -> List[str]:
    #extracts image URLs from product page
    images = []
    images_div = soup.find(class_="product-gallery")
    if not images_div:
        return images
    base = "https://www.upominkireligijne.pl"

    for a in images_div.select("a.js__gallery-anchor-image"):
        href = a.get("href")
        if href:
            url = href if href.startswith("http") else base + href
            images.append(url)
    return images


def _extract_breadcrumbs(soup: BeautifulSoup) -> Tuple[str, str]:
    # exracts category and subcategory from breadcrumbs
    breadcrumbs = soup.find("nav", class_="breadcrumbs")
    items =[]
    if breadcrumbs:
        for a in breadcrumbs.find_all("a", class_ = "breadcrumbs__list-item-link"):
            text = a.get_text(strip=True)
            if text and text != "upominkireligijne.pl":
                items.append(text)

    main_category = items[0] if len(items) > 0 else ""
    subcategory = items[1] if len(items) > 1 else ""
    return main_category, subcategory

def _extract_desc_attr(soup: BeautifulSoup) -> Tuple[str, Dict[str, str]]:
    # extracts description and attributes from product page

    description = ""
    attributes: Dict[str, str] = {}
    desc_div = soup.find("div", class_="product-description__content")

    if desc_div:
    
        for li in desc_div.find_all("li"):
            text = li.get_text(" ", strip=True)
            if ":" in text:
                key, value = text.split(":", 1)
                key_c = key.strip()
                val_c = value.strip()
                if key_c and val_c:
                    attributes[key_c] = val_c


            for p in li.find_all("p"):
                p.unwrap()

        for tag in desc_div.find_all(True):
            tag.attrs = {k: v for k, v in tag.attrs.items() if k in ["href", "src"]}

        description = desc_div.decode_contents().strip()

    return description, attributes

def _extract_vat(soup: BeautifulSoup) -> float:
    # extracts vat
    vat_div = soup.find("div", class_="vat-info")
    if vat_div:
        text = vat_div.get_text(strip=True)
        match = re.search(r"(\d+)%", text)
        if match:
            return float(match.group(1))
    return 23.0


def parse_product_page(html: str, url: str) -> Product:
    soup = BeautifulSoup(html, "html.parser")

    # Extract product details from json on page
    prod_info = soup.find("script", id="product-info")
    raw = json.loads(prod_info.string.strip()) if prod_info else {}

    product_id = raw.get("id")
    if not product_id:
        raise ValueError("Product ID not found in the page.")
    name = raw.get("name")
    if not name:
        raise ValueError("Product name not found in the page.")

    price = raw.get("price")
    if price is None:
        raise ValueError("Product price not found in the page.")


    category, subcategory = _extract_breadcrumbs(soup)
    description, attributes = _extract_desc_attr(soup)
    
    producer = raw.get("producer")
    if not producer:
        raise ValueError("Product producer not found in the page.")
    if producer:
        attributes["Producent"] = producer

    vat = _extract_vat(soup)
    images = _extract_images(soup)

    return Product(
        id=product_id,
        url=url,
        name=name,
        price=price,
        vat=vat,
        category=category,
        subcategory=subcategory,
        description=description,
        attributes=attributes,
        weight_kg=None,
        images = images,
    )
