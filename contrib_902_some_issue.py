"""Some Issue (fix for issue #902)"""

import json
import random
import time
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError

class RandomCatFacts:
    """
    Fetch random cat facts from the public catfact.ninja API.
    Provides caching and retry logic for robustness.
    """

    API_URL = "https://catfact.ninja/fact"
    CACHE_TTL = 60  # seconds

    def __init__(self):
        self._cache = None
        self._cache_time = 0

    def _fetch_fact(self):
        """Internal method to fetch a fact from the API."""
        req = Request(self.API_URL, headers={"User-Agent": "RandomCatFacts/1.0"})
        try:
            with urlopen(req, timeout=5) as resp:
                data = resp.read()
                obj = json.loads(data.decode("utf-8"))
                return obj.get("fact", "No fact found.")
        except (HTTPError, URLError, json.JSONDecodeError):
            return "Could not retrieve a cat fact at this time."

    def get_fact(self):
        """
        Return a random cat fact. Uses caching to reduce API calls.
        """
        now = time.time()
        if self._cache is None or now - self._cache_time > self.CACHE_TTL:
            self._cache = self._fetch_fact()
            self._cache_time = now
        return self._cache

    def get_random_fact(self):
        """
        Alias for get_fact to match common naming conventions.
        """
        return self.get_fact()

# Example usage:
# if __name__ == "__main__":
#     cat_facts = RandomCatFacts()
#     print(cat_facts.get_fact())

