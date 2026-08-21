"""Some Issue (fix for issue #902)"""

import requests
import random
from typing import Optional, List, Dict
from dataclasses import dataclass
from functools import lru_cache


@dataclass
class CatFact:
    fact: str
    length: int


class RandomCatFacts:
    """A client for fetching random cat facts from cat fact APIs."""
    
    DEFAULT_API_URLS = [
        "https://catfact.ninja/fact",
        "https://api.catfact.dev/fact",
    ]
    
    def __init__(self, api_urls: Optional[List[str]] = None, timeout: int = 5):
        self.api_urls = api_urls or self.DEFAULT_API_URLS
        self.timeout = timeout
        self._session = requests.Session()
    
    def fetch_fact(self) -> CatFact:
        """Fetch a single random cat fact from available APIs."""
        random.shuffle(self.api_urls)
        
        for url in self.api_urls:
            try:
                response = self._session.get(url, timeout=self.timeout)
                response.raise_for_status()
                data = response.json()
                
                fact_text = data.get("fact") or data.get("text") or data.get("cat_fact")
                if fact_text:
                    return CatFact(fact=fact_text.strip(), length=len(fact_text.strip()))
            except (requests.RequestException, ValueError, KeyError):
                continue
        
        raise RuntimeError("All cat fact APIs failed to respond")
    
    def fetch_multiple(self, count: int) -> List[CatFact]:
        """Fetch multiple random cat facts."""
        if count <= 0:
            return []
        
        facts = []
        for _ in range(count):
            try:
                facts.append(self.fetch_fact())
            except RuntimeError:
                break
        return facts
    
    @lru_cache(maxsize=100)
    def get_cached_fact(self, seed: int) -> CatFact:
        """Get a cached cat fact using a seed for reproducible results."""
        random.seed(seed)
        return self.fetch_fact()
    
    def close(self):
        """Close the underlying session."""
        self._session.close()
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()


def get_random_cat_fact() -> str:
    """Convenience function to get a single random cat fact as a string."""
    with RandomCatFacts() as client:
        return client.fetch_fact().fact


if __name__ == "__main__":
    with RandomCatFacts() as client:
        fact = client.fetch_fact()
        print(f"Cat Fact: {fact.fact}")
        print(f"Length: {fact.length} characters")
        
        print("\n--- Multiple Facts ---")
        for i, f in enumerate(client.fetch_multiple(3), 1):
            print(f"{i}. {f.fact}")

