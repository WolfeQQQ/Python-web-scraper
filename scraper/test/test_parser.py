from pathlib import Path
import sys
from crawler import extract_categories_link, extract_products_link  
from model import Product  
from parser import parse_product_page  
import pytest
from pydantic import ValidationError

SCRAPER_DIR = Path(__file__).resolve().parents[1]
if str(SCRAPER_DIR) not in sys.path:
    sys.path.insert(0, str(SCRAPER_DIR))


FIXTURES_DIR = Path(__file__).resolve().parent

def test_extract_categories_from_local_html():
    html = (FIXTURES_DIR / "main_page.html").read_text(encoding="utf-8")
    categories = extract_categories_link(html)

    assert len(categories) >= 4
    titles = [c["title"] for c in categories]
    assert "IKONY I OBRAZY" in titles
    assert "DEWOCJONALIA" in titles
    assert "KSIĄŻKI RELIGIJNE" in titles
    assert all(c["url"].startswith("https://www.upominkireligijne.pl/") for c in categories)


def test_extract_products_links_from_local_html():
    html = (FIXTURES_DIR / "sample_category_page.html").read_text(encoding="utf-8")
    links = extract_products_link(html)

    assert len(links) > 0
    assert all(link.startswith("https://www.upominkireligijne.pl/") for link in links)


def test_parse_product_from_local_html():
    html = (FIXTURES_DIR / "sample_product.html").read_text(encoding="utf-8")
    url = "https://www.upominkireligijne.pl/brelok-benedykta"
    product = parse_product_page(html, url)

    assert isinstance(product, Product)
    assert product.id == "5764"
    assert product.name == "Metalowy brelok dwustronny klucz Św. Benedykta"
    assert product.price > 0
    assert product.vat == 23.0
    assert product.category == "DEWOCJONALIA"
    assert product.subcategory == "Gadżety religijne"
    assert len(product.description) > 0
    assert product.attributes.get("Producent") == "Produkt polski"
    assert len(product.images) >= 1


def test_parser_rejects_broken_html():
    broken_html = "<html><body><h1>Brak danych produktu</h1></body></html>"
    with pytest.raises(ValueError):
        parse_product_page(broken_html, "https://www.upominkireligijne.pl/broken")


@pytest.mark.parametrize(
    "overrides",
    [
        {"name": ""},
        {"price": 0},
        {"price": -15.50},
        {"category": ""},
        {"subcategory": ""},
        {"description": ""},
        {"images": []},
    ],
)
def test_schema_rejects_incomplete_records(overrides: dict):
    valid_data = {
        "id": "5764",
        "url": "https://www.upominkireligijne.pl/brelok-benedykta",
        "name": "Metalowy brelok dwustronny klucz Św. Benedykta",
        "price": 19.99,
        "vat": 23.0,
        "category": "DEWOCJONALIA",
        "subcategory": "Gadżety religijne",
        "description": "<p>Opis produktu</p>",
        "attributes": {"Producent": "Produkt polski"},
        "weight_kg": None,
        "images": ["https://www.upominkireligijne.pl/img1.jpg"],
    }
    valid_data.update(overrides)

    with pytest.raises(ValidationError):
        Product(**valid_data)