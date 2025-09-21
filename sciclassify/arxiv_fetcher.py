# sciclassify/arxiv_fetcher.py

import requests
import xml.etree.ElementTree as ET
from typing import List, Dict
from urllib.parse import quote

ARXIV_API = "http://export.arxiv.org/api/query"

def search_arxiv(query: str, max_results: int = 10) -> List[Dict]:
    """
    Query arXiv API and return metadata about papers matching the search.
    """
    search_query = quote(query)
    url = f"{ARXIV_API}?search_query=all:{search_query}&max_results={max_results}"
    response = requests.get(url)

    if response.status_code != 200:
        print(f"[ERROR] Failed to fetch from arXiv: {response.status_code}")
        return []

    # Parse XML response
    root = ET.fromstring(response.text)
    entries = []

    for entry in root.findall("{http://www.w3.org/2005/Atom}entry"):
        title = entry.find("{http://www.w3.org/2005/Atom}title").text.strip()
        abstract = entry.find("{http://www.w3.org/2005/Atom}summary").text.strip()
        authors = [
            author.find("{http://www.w3.org/2005/Atom}name").text
            for author in entry.findall("{http://www.w3.org/2005/Atom}author")
        ]
        links = entry.findall("{http://www.w3.org/2005/Atom}link")
        pdf_link = next((l.attrib["href"] for l in links if l.attrib.get("title") == "pdf"), None)

        entries.append({
            "title": title,
            "abstract": abstract,
            "authors": authors,
            "pdf_url": pdf_link
        })

    return entries
