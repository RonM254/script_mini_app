import urllib.parse
import requests
from bs4 import BeautifulSoup

# ── CONFIGURATION & HEADERS ──────────────────────────────────────────────────

WIKI_HEADERS = {
    "User-Agent": "WikiBritannicaApp/1.0 (Educational Project; Contact: learner@example.com)",
}

BRITANNICA_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/125.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "en-US,en;q=0.9",
}

WIKI_API_URL = "https://en.wikipedia.org/w/api.php"

# ── DEMO FALLBACK DATA ────────────────────────────────────────────────────────

WIKI_DEMO_DATA = {
    "machine learning": {
        "title": "Machine Learning",
        "summary": (
            "Machine learning (ML) is a field of study in artificial intelligence concerned "
            "with the development and study of statistical algorithms that can learn from "
            "data and generalize to unseen data, and thus perform tasks without explicit "
            "instructions. Recently, artificial neural networks have been able to surpass many "
            "previous approaches in performance. ML finds application in many fields, including "
            "natural language processing, computer vision, speech recognition, email filtering, "
            "agriculture, and medicine."
        ),
        "url": "https://en.wikipedia.org/wiki/Machine_learning",
    },
    "albert einstein": {
        "title": "Albert Einstein",
        "summary": (
            "Albert Einstein was a German-born theoretical physicist who is widely held to be "
            "one of the greatest and most influential scientists of all time. He developed the "
            "theory of relativity, one of the two pillars of modern physics alongside quantum "
            "mechanics. His work is also known for its influence on the philosophy of science. "
            "He received the 1921 Nobel Prize in Physics for his discovery of the law of the "
            "photoelectric effect, a pivotal step in the development of quantum theory."
        ),
        "url": "https://en.wikipedia.org/wiki/Albert_Einstein",
    },
}

BRITANNICA_DEMO_SEARCH_RESULTS = [
    {
        "title": "artificial intelligence",
        "url": "https://www.britannica.com/topic/artificial-intelligence",
        "snippet": (
            "Artificial intelligence (AI), the ability of a digital computer or "
            "computer-controlled robot to perform tasks commonly associated with "
            "intelligent beings."
        ),
    },
    {
        "title": "machine learning",
        "url": "https://www.britannica.com/topic/machine-learning",
        "snippet": (
            "Machine learning, in artificial intelligence, a discipline concerned with "
            "the design and development of algorithms and techniques that allow computers to learn."
        ),
    },
]

BRITANNICA_DEMO_ARTICLE = {
    "title": "Artificial Intelligence",
    "content": (
        "Artificial intelligence (AI), the ability of a digital computer or computer-controlled robot "
        "to perform tasks commonly associated with intelligent beings. The term is frequently applied "
        "to the project of developing systems endowed with the intellectual processes characteristic of "
        "humans, such as the ability to reason, discover meaning, generalize, or learn from past experience."
        "\n\n"
        "Since the development of the digital computer in the 1940s, it has been demonstrated that computers "
        "can be programmed to carry out very complex tasks—as, for example, discovering proofs for "
        "mathematical theorems or playing chess—with great proficiency. Still, despite continuing "
        "advances in computer processing speed and memory capacity, there are as yet no programs that "
        "can match human flexibility over wider domains or in tasks requiring much everyday knowledge."
        "\n\n"
        "On the other hand, some programs have attained the performance levels of human experts and "
        "professionals in performing certain specific tasks, so that artificial intelligence in this limited "
        "sense is found in applications as diverse as medical diagnosis, computer search engines, and voice "
        "or handwriting recognition."
    ),
    "url": "https://www.britannica.com/topic/artificial-intelligence",
}

# ── WIKIPEDIA INTEGRATION ────────────────────────────────────────────────────

def _is_wiki_blocked(html: str) -> bool:
    """Check if Wikipedia returned a block page instead of API data."""
    return "Wikimedia Error" in html or "Just a moment" in html

def search_wikipedia(topic: str) -> list[str]:
    """Search Wikipedia for articles matching the topic."""
    params = {
        "action": "query",
        "list": "search",
        "srsearch": topic,
        "format": "json",
        "srlimit": 5,
    }
    try:
        response = requests.get(WIKI_API_URL, headers=WIKI_HEADERS, params=params, timeout=10)
        if _is_wiki_blocked(response.text):
            print("[Wikipedia] API request was blocked (likely by network/firewall)")
            return []

        data = response.json()
        search_results = data.get("query", {}).get("search", [])
        return [item["title"] for item in search_results]
    except (requests.RequestException, ValueError) as e:
        print(f"[Wikipedia] Search failed: {e}")
        return []

def get_wikipedia_summary(topic: str, sentences: int = 5) -> dict:
    """Get a summary of a Wikipedia article."""
    titles = search_wikipedia(topic)
    if not titles:
        key = topic.lower().strip()
        if key in WIKI_DEMO_DATA:
            return {**WIKI_DEMO_DATA[key], "demo": True}
        return {"error": f"No Wikipedia results for '{topic}'. Check your internet connection."}

    title = titles[0]
    params = {
        "action": "query",
        "prop": "extracts",
        "exintro": True,
        "explaintext": True,
        "exsentences": sentences,
        "titles": title,
        "format": "json",
    }
    try:
        response = requests.get(WIKI_API_URL, headers=WIKI_HEADERS, params=params, timeout=10)
        if _is_wiki_blocked(response.text):
            key = topic.lower().strip()
            if key in WIKI_DEMO_DATA:
                return {**WIKI_DEMO_DATA[key], "demo": True}
            return {"error": "Wikipedia API is blocked in your network. Try from home."}

        data = response.json()
        pages = data.get("query", {}).get("pages", {})
        page = next(iter(pages.values()))

        if "extract" not in page:
            return {"error": f"Article '{title}' exists but has no extract available."}

        return {
            "title": page.get("title", title),
            "summary": page["extract"],
            "url": f"https://en.wikipedia.org/wiki/{title.replace(' ', '_')}",
        }
    except (requests.RequestException, ValueError) as e:
        return {"error": f"Failed to fetch article: {e}"}

# ── BRITANNICA INTEGRATION ───────────────────────────────────────────────────

def _fetch_britannica_html(url: str, timeout: int = 10) -> str | None:
    """Download a URL's HTML content."""
    try:
        response = requests.get(url, headers=BRITANNICA_HEADERS, timeout=timeout)
        response.raise_for_status()
        if "Just a moment" in response.text or "cloudflare" in response.text.lower():
            print("[Britannica] Blocked by Cloudflare bot protection")
            return None
        return response.text
    except requests.RequestException as e:
        print(f"[Britannica] Request failed for {url}: {e}")
        return None

def search_britannica(topic: str) -> list[dict]:
    """Search Britannica for articles matching the topic via web scraping."""
    search_url = f"https://www.britannica.com/search?query={urllib.parse.quote(topic)}"
    html = _fetch_britannica_html(search_url)

    if not html:
        return [{**item, "demo": True} for item in BRITANNICA_DEMO_SEARCH_RESULTS]

    soup = BeautifulSoup(html, "lxml")
    results = []

    for item in soup.select("li.result"):
        link_tag = item.find("a", href=True)
        if not link_tag:
            continue

        title = link_tag.get_text(strip=True)
        url = link_tag["href"]
        if not url.startswith("http"):
            url = "https://www.britannica.com" + url

        snippet_tag = item.find("p") or item.find("span")
        snippet = snippet_tag.get_text(strip=True) if snippet_tag else ""

        if title:
            results.append({"title": title, "url": url, "snippet": snippet})

    if not results:
        # Fallback: broader search selector
        for link_tag in soup.select("a[href*='/topic/']"):
            title = link_tag.get_text(strip=True)
            url = link_tag["href"]
            if not url.startswith("http"):
                url = "https://www.britannica.com" + url
            if title and len(title) > 3:
                results.append({"title": title, "url": url, "snippet": ""})
                if len(results) >= 5:
                    break

    return results[:5] if results else [{**item, "demo": True} for item in BRITANNICA_DEMO_SEARCH_RESULTS]

def get_britannica_article(url: str) -> dict:
    """Fetch and parse a single Britannica article page."""
    html = _fetch_britannica_html(url)

    if not html:
        return {**BRITANNICA_DEMO_ARTICLE, "demo": True}

    soup = BeautifulSoup(html, "lxml")
    title_tag = soup.find("h1")
    title = title_tag.get_text(strip=True) if title_tag else "Unknown Title"

    content = ""
    for selector in ["div.topic-content", "div.article-content", "article", "div.morpheme"]:
        content_div = soup.select_one(selector)
        if content_div:
            paragraphs = content_div.find_all("p")
            content = "\n\n".join(p.get_text(strip=True) for p in paragraphs if p.get_text(strip=True))
            break

    if not content:
        paragraphs = soup.find_all("p")
        content = "\n\n".join(
            p.get_text(strip=True)
            for p in paragraphs
            if p.get_text(strip=True) and len(p.get_text(strip=True)) > 50
        )

    if len(content) > 3000:
        content = content[:3000] + "..."

    return {
        "title": title,
        "content": content or "Could not extract article content. The page structure may have changed.",
        "url": url,
    }
