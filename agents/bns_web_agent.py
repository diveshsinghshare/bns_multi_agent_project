import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from typing import List
import os
from dotenv import load_dotenv
from serpapi import GoogleSearch  # pip install google-search-results

class InternetSearchAgent:
    def __init__(self):
        load_dotenv()

        # Default fallback data
        self.default_data = {
            "Bharatiya Nyaya Sanhita": [
                "The Bharatiya Nyaya Sanhita (BNS) Bill 2023 is a proposed law to replace parts of the Indian Penal Code (IPC).",
                "It aims to modernize criminal law in India by simplifying and rationalizing offences and punishments.",
                "The BNS 2023 includes changes to sedition, defamation, and other sections to reflect current contexts.",
            ],
            "Criminal Law Reform": [
                "BNS 2023 is part of a broader reform to India’s criminal justice system.",
                "It seeks to make criminal law more accessible, with clearer definitions of crimes.",
            ],
            "Legal Impact of BNS": [
                "Law experts argue the BNS 2023 could reduce litigation by clarifying ambiguous offences.",
                "BNS 2023 may impact how sedition and defamation cases are prosecuted under the new penal framework."
            ]
        }

    def web_search(self, query: str, top_k: int = 3) -> List[str]:
        results = []

        api_key = os.getenv("SERPAPI_API_KEY")
        if api_key:
            try:
                params = {
                    "engine": "google",
                    "q": query,
                    "api_key": api_key,
                    "num": top_k
                }
                search = GoogleSearch(params)
                response = search.get_dict()

                organic_results = response.get("organic_results", [])
                for result in organic_results[:top_k]:
                    snippet = result.get("snippet") or result.get("title")
                    if snippet:
                        results.append(snippet)

            except Exception as e:
                print(f"⚠ Web search failed: {e}")

        # Fallback to mock data if no internet or no API key
        if not results:
            for key, snippets in self.default_data.items():
                if key.lower() in query.lower():
                    results.extend(snippets[:top_k])

        if not results:
            results = [f"No results found for '{query}'"]

        return results[:top_k]


# Example usage
if __name__ == "__main__":
    agent = InternetSearchAgent()
    query = "murder law BNS"
    snippets = agent.web_search(query, top_k=3)

    for i, s in enumerate(snippets, 1):
        print(f"{i}. {s}")
