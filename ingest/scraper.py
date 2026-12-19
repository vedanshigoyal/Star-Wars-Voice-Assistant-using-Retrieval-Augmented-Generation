# ingest/scraper.py
import requests
from bs4 import BeautifulSoup
from config import SOURCE_URLS, TOPIC_NAME


def scrape_full_page(url: str) -> list[dict]:
    response = requests.get(url, timeout=15, headers={"User-Agent": "Mozilla/5.0"})
    soup = BeautifulSoup(response.text, "html.parser")

    for tag in soup(["script", "style", "sup", "figure", ".mw-editsection", ".navbox", ".reflist", ".references"]):
        tag.decompose()

    content_div = soup.find("div", {"id": "mw-content-text"})
    if not content_div:
        return []

    sections = []
    current_section = "Introduction"
    current_text = []

    for element in content_div.find_all(["h2", "h3", "h4", "p", "li", "tr"]):
        tag = element.name

        if tag in ["h2", "h3", "h4"]:
            if current_text:
                sections.append({
                    "section": current_section,
                    "text": " ".join(current_text).strip()
                })
                current_text = []
            current_section = element.get_text(strip=True).replace("[edit]", "")

        elif tag in ["p", "li"]:
            text = element.get_text(strip=True)
            if text and len(text) > 30:
                current_text.append(text)

        elif tag == "tr":
            cells = [td.get_text(strip=True) for td in element.find_all(["td", "th"])]
            row_text = " | ".join(c for c in cells if c)
            if row_text and len(row_text) > 20:
                current_text.append(row_text)

    if current_text:
        sections.append({
            "section": current_section,
            "text": " ".join(current_text).strip()
        })

    return sections


def chunk_text(text: str, chunk_size: int = 400, overlap: int = 50) -> list[str]:
    words = text.split()
    chunks = []
    i = 0
    while i < len(words):
        chunk = " ".join(words[i:i + chunk_size])
        chunks.append(chunk)
        i += chunk_size - overlap
    return chunks


def load_all_pages() -> list[dict]:
    all_chunks = []

    for url in SOURCE_URLS:
        print(f"Scraping: {url} ...")
        sections = scrape_full_page(url)

        page_title = url.split("/wiki/")[-1].replace("_", " ") if "/wiki/" in url else TOPIC_NAME

        for section in sections:
            chunks = chunk_text(section["text"])
            for i, chunk in enumerate(chunks):
                safe_section = section["section"].replace(" ", "_")[:40]
                safe_title = page_title.replace(" ", "_")[:30]
                all_chunks.append({
                    "text": chunk,
                    "source": f"{page_title} - {section['section']}",
                    "chunk_id": f"{safe_title}_{safe_section}_{i}"
                })

        print(f"  ✓ {len(sections)} sections from {page_title}")

    print(f"\n✓ Total: {len(all_chunks)} chunks from {len(SOURCE_URLS)} page(s)")
    return all_chunks


if __name__ == "__main__":
    chunks = load_all_pages()
    for c in chunks[:3]:
        print(f"\n[{c['source']}]\n{c['text'][:200]}...")
