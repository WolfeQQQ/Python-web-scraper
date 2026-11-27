import time
from urllib.parse import urljoin, urlparse
from urllib.robotparser import RobotFileParser
import requests
from logger import get_logger

BASE = "https://www.upominkireligijne.pl/"
USER_AGENT = "ProjektBE-PG"
logger = get_logger("scraper.client")

class ScraperClient:
    def __init__(self, delay: float = 1.0):
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": USER_AGENT})
        self._initRobots()
        self.delay = max(delay, self._get_robots_delay())

    def _initRobots(self):
        self.robot_parser = RobotFileParser()
        robots = urljoin(BASE, "/robots.txt")

        try:
            resp = self.session.get(robots, timeout=10)
            if resp.ok:
                merged_lines: list[str] = []
                seen_wildcard = False
                for line in resp.text.splitlines():
                    if line.strip().lower() == "user-agent: *":
                        if seen_wildcard:
                            continue
                        seen_wildcard = True
                    merged_lines.append(line)
                self.robot_parser.parse(merged_lines)
            else:
                self.robot_parser.allow_all = True

            self.robot_parser.set_url(robots)
            self.robot_parser.read()

        except Exception as e:
            logger.warning("no robots.txt found: %s", e)
            self.robot_parser.allow_all = True

    def _get_robots_delay(self) -> float:
        delays = [1.0]
        crawl_delay = self.robot_parser.crawl_delay(USER_AGENT)
        if crawl_delay is not None:
            delays.append(float(crawl_delay))
        req_rate = self.robot_parser.request_rate(USER_AGENT)
        if req_rate is not None and req_rate.requests > 0:
            delays.append(req_rate.seconds / req_rate.requests)
        return max(delays)

    def _fetch(self, url: str) -> requests.Response:
        full_url = url if urlparse(url).scheme else urljoin(BASE, url)
        if not self.robot_parser.can_fetch(USER_AGENT, full_url):
            raise PermissionError(f"{full_url} disallowed by robots.txt")

        time.sleep(self.delay)
        response = self.session.get(full_url, timeout=15)
        response.raise_for_status()
        return response

    def get(self, url: str) -> str:
        return self._fetch(url).text

    def get_bytes(self, url: str) -> bytes:
        return self._fetch(url).content