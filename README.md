# Web Scraper Pipeline

A modular web scraping pipeline designed to crawl product categories, extract structured product metadata, download product images, and validate scraped records against strict Pydantic schemas. 

## Project Structure

```text
.
├── scraper/
│   ├── main.py              # Entry point orchestrating the scraping pipeline
│   ├── client.py            # HTTP client
│   ├── crawler.py           # Category and product URL discovery
│   ├── parser.py            # HTML parsing and data extraction
│   ├── model.py             # Pydantic data models
│   ├── images.py            # Product image downloader
│   ├── logger.py            # Logging configuration
│   ├── requirements.txt     # Project dependencies
│   └── test/
│       ├── test_parser.py               # Automated pytest suite for HTML parsing
│       ├── main_page.html               # Local HTML fixture for main page
│       ├── sample_category_page.html    # Local HTML fixture for category listing
│       └── sample_product.html          # Local HTML fixture for product details
└── scraper-results/
    └── sample.json          # Example validated JSON output
```

## Setup & Installation

1. **Clone the repository and navigate to the project directory:**
   ```bash
   git clone https://github.com/WolfeQQQ/Python-web-scraper.git
   cd Python-web-scraper
   ```

2. **Create and activate a virtual environment (`venv`):**

   * **Linux / macOS:**
     ```bash
     python3 -m venv .venv
     source .venv/bin/activate
     ```

   * **Windows (PowerShell):**
     ```powershell
     python -m venv .venv
     .venv\Scripts\Activate.ps1
     ```

   * **Windows (Command Prompt):**
     ```cmd
     python -m venv .venv
     .venv\Scripts\activate.bat
     ```

3. **Install dependencies:**
   ```bash
   pip install -r scraper/requirements.txt
   ```

## Usage

Run from the root directory:

```bash
python scraper/main.py
```

Scraped JSON records, downloaded images, and logs will be saved to the `scraper-results/` directory.

## Running Unit Tests

tests validate the HTML parsing logic offline against local HTML snapshots (`scraper/test/*.html`).

To run the tests with `pytest`:

```bash
pytest scraper/test/
```

For more verbose test output:

```bash
pytest -v scraper/test/
```