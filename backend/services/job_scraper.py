import json
import re

import httpx
from bs4 import BeautifulSoup


class JobPostingScraper:
    """Extracts job posting content from URLs or processes pasted text."""

    USER_AGENT = (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )

    async def extract_from_url(self, url: str) -> dict:
        """Extract job posting content from a URL."""
        try:
            async with httpx.AsyncClient(
                follow_redirects=True,
                timeout=15.0,
                headers={"User-Agent": self.USER_AGENT},
            ) as client:
                response = await client.get(url)
                response.raise_for_status()
        except httpx.HTTPError as e:
            return {
                "error": f"Could not fetch URL: {str(e)}",
                "fallback": True,
                "raw_text": "",
            }

        soup = BeautifulSoup(response.text, "html.parser")

        # Try structured data first (JSON-LD)
        json_ld = self._extract_json_ld(soup)
        if json_ld:
            return json_ld

        # Fallback: general content extraction
        return {
            "title": self._extract_title(soup),
            "company": self._extract_company(soup),
            "description": self._extract_description(soup),
            "raw_text": self._get_clean_text(soup),
        }

    def parse_pasted_text(self, text: str) -> dict:
        """Process user-pasted job description text."""
        return {
            "title": self._infer_title(text),
            "company": self._infer_company(text),
            "description": text,
            "raw_text": text,
        }

    def _extract_json_ld(self, soup: BeautifulSoup) -> dict | None:
        """Extract structured job posting data from JSON-LD markup."""
        for script in soup.find_all("script", type="application/ld+json"):
            try:
                data = json.loads(script.string)
                if isinstance(data, list):
                    data = next(
                        (d for d in data if d.get("@type") == "JobPosting"), None
                    )
                if data and data.get("@type") == "JobPosting":
                    return {
                        "title": data.get("title", ""),
                        "company": (
                            data.get("hiringOrganization", {}).get("name", "")
                            if isinstance(data.get("hiringOrganization"), dict)
                            else ""
                        ),
                        "description": self._html_to_text(
                            data.get("description", "")
                        ),
                        "location": self._extract_location_from_jsonld(data),
                        "raw_text": self._html_to_text(
                            data.get("description", "")
                        ),
                    }
            except (json.JSONDecodeError, StopIteration):
                continue
        return None

    def _extract_title(self, soup: BeautifulSoup) -> str:
        # Try common job title selectors
        for selector in [
            "h1.job-title",
            "h1.posting-headline",
            'h1[data-testid="jobTitle"]',
            "h1",
        ]:
            el = soup.select_one(selector)
            if el and el.get_text(strip=True):
                return el.get_text(strip=True)
        title_tag = soup.find("title")
        return title_tag.get_text(strip=True) if title_tag else ""

    def _extract_company(self, soup: BeautifulSoup) -> str:
        for selector in [
            ".company-name",
            '[data-testid="companyName"]',
            ".posting-categories .sort-by-team",
        ]:
            el = soup.select_one(selector)
            if el and el.get_text(strip=True):
                return el.get_text(strip=True)
        return ""

    def _extract_description(self, soup: BeautifulSoup) -> str:
        for selector in [
            ".job-description",
            ".posting-page",
            "#job-details",
            '[data-testid="jobDescription"]',
            "article",
            "main",
        ]:
            el = soup.select_one(selector)
            if el:
                return el.get_text(separator="\n", strip=True)
        return self._get_clean_text(soup)

    def _get_clean_text(self, soup: BeautifulSoup) -> str:
        for tag in soup(["script", "style", "nav", "footer", "header"]):
            tag.decompose()
        return soup.get_text(separator="\n", strip=True)[:10000]

    def _html_to_text(self, html: str) -> str:
        if "<" in html:
            return BeautifulSoup(html, "html.parser").get_text(
                separator="\n", strip=True
            )
        return html

    def _extract_location_from_jsonld(self, data: dict) -> str:
        loc = data.get("jobLocation", {})
        if isinstance(loc, dict):
            addr = loc.get("address", {})
            if isinstance(addr, dict):
                parts = [
                    addr.get("addressLocality", ""),
                    addr.get("addressRegion", ""),
                ]
                return ", ".join(p for p in parts if p)
        return ""

    def _infer_title(self, text: str) -> str:
        lines = text.strip().split("\n")
        if lines:
            first = lines[0].strip()
            if len(first) < 120:
                return first
        return ""

    def _infer_company(self, text: str) -> str:
        patterns = [
            r"(?:at|@)\s+([A-Z][A-Za-z0-9\s&.]+)",
            r"Company:\s*(.+)",
            r"Organization:\s*(.+)",
        ]
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(1).strip()
        return ""
