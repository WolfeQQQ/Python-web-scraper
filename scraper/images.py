import io 
from pathlib import Path
from PIL import Image
from client import ScraperClient
from logger import get_logger

BASE_DIR = Path(__file__).resolve().parent
RESULTS = BASE_DIR.parent / "scraper-results"

IMAGES_DIR = RESULTS / "images"
logger = get_logger("scraper.images")

MIN = 800
MAX = 1600 
MAX_SIZE = 300 * 1024

def modify(raw: bytes, out: Path):

    with Image.open(io.BytesIO(raw)) as img:
        if img.mode in ("RGBA", "LA", "P"):
            background = Image.new("RGB", img.size, (255, 255, 255))
            rgba = img.convert("RGBA")
            background.paste(rgba, mask=rgba.split()[3])
            img = background
        elif img.mode != "RGB":
            img = img.convert("RGB")

        width, height = img.size
        longest = max(width,height)

        if longest > MAX:
            scale = MAX / longest
            img = img.resize((round(width*scale), round(height*scale)), Image.Resampling.LANCZOS)
        elif longest < MIN:
            scale = MIN / longest
            img = img.resize((round(width*scale), round(height*scale)), Image.Resampling.LANCZOS)

        quality = 90
        while quality >= 30: 
            buffer = io.BytesIO()
            img.save(buffer, format="JPEG", quality=quality, optimize=True)
            if buffer.tell() <= MAX_SIZE:
                out.write_bytes(buffer.getvalue())
                return
            quality -=5

        while max(img.size) > MIN:
            width, height = img.size
            longest = max(MIN, round(max(width,height)*0.9))
            scale = longest / max(width,height)
            img = img.resize((round(width*scale), round(height *scale)), Image.Resampling.LANCZOS)

            for quality in range(90, 30, -5):
                buffer = io.BytesIO()
                img.save(buffer, format="JPEG", quality = quality, optimize = True)
                if buffer.tell() <= MAX_SIZE:
                    out.write_bytes(buffer.getvalue())
                    return

        raise ValueError(f"Couldn't compress {out.name}")


def download_images(products: list[dict], client: ScraperClient):

    IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    downloaded = 0

    for product in products:
        id = str(product.get("id", "")).strip()
        images = product.get("images", [])
        if not id or not images:
            continue

        for idx, url in enumerate(images, start=1):
            out = IMAGES_DIR / f"{id}_{idx}.jpg"

            if out.exists():
                continue

            logger.info("downloading image: %s", url)
            try:
                raw = client.get_bytes(url)
                modify(raw, out)
                downloaded += 1

            except Exception as e:
                logger.error("Failed image %s (%s): %s", url, out.name, e)

    logger.info("downloaded %d images", downloaded)

