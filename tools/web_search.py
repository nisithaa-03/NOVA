from urllib.parse import quote

import requests
from bs4 import BeautifulSoup

from config import settings


class WebSearchTool:
    def __init__(self):
        self.provider = settings.search_provider.lower()

    def search(self, query: str, max_results: int = 5) -> dict:
        query = query.strip()
        if not query:
            raise ValueError("Search query is required.")
        if self.provider == "google" and settings.search_api_key and settings.search_engine_id:
            return self._google_search(query, max_results)
        if self.provider != "duckduckgo":
            return {"results": [], "warning": f"Unsupported search provider: {self.provider}"}
        return self._duckduckgo_search(query, max_results)

    def _google_search(self, query: str, max_results: int) -> dict:
        response = requests.get(
            "https://www.googleapis.com/customsearch/v1",
            params={
                "key": settings.search_api_key,
                "cx": settings.search_engine_id,
                "q": query,
                "num": max(1, min(max_results, 10)),
            },
            timeout=15,
        )
        response.raise_for_status()
        results = [
            {
                "title": item.get("title", ""),
                "url": item.get("link", ""),
                "summary": item.get("snippet", ""),
            }
            for item in response.json().get("items", [])
        ]
        return {"results": results, "provider": "Google Custom Search"}

    def _duckduckgo_search(self, query: str, max_results: int) -> dict:
        response = requests.get(
            f"https://html.duckduckgo.com/html/?q={quote(query)}",
            headers={"User-Agent": "NOVA-Research-Agent/1.0"},
            timeout=15,
        )
        response.raise_for_status()
        soup = BeautifulSoup(response.text, "html.parser")
        results = []
        for item in soup.select(".result"):
            link = item.select_one(".result__a")
            snippet = item.select_one(".result__snippet")
            if not link:
                continue
            results.append(
                {
                    "title": link.get_text(" ", strip=True),
                    "url": link.get("href", ""),
                    "summary": snippet.get_text(" ", strip=True) if snippet else "",
                }
            )
            if len(results) >= max_results:
                break
        return {
            "results": results,
            "provider": "DuckDuckGo",
            "warning": "" if results else "No search results were returned.",
        }
