"""
Study-resource finder.

This is a plain scrape/API lookup — no Groq / LLM call anywhere in this
file — so a student asking for study resources repeatedly never touches
the LLM rate limit. Three sources are tried, in order, and the first one
that returns anything wins:

1. html.duckduckgo.com/html/  — the richer results page.
2. lite.duckduckgo.com/lite/  — a simpler page that DuckDuckGo's anti-bot
   layer tends to block less often.
3. Wikipedia's public search API — no scraping involved (an official,
   documented endpoint), so it isn't subject to DuckDuckGo's bot
   detection at all. Trades tutorial-style hits for guaranteed,
   always-available reference material, and only runs if both DDG
   attempts above come back empty.

DuckDuckGo's anti-bot layer can silently block or drop scrape requests
(empty results, or even a forcibly reset connection) regardless of the
User-Agent used, so #3 exists as a safety net that keeps the feature
working end-to-end even when DDG blocks both of the above.
"""
import logging
from urllib.parse import urlparse, parse_qs, unquote

import requests
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)

_HTML_SEARCH_URL = "https://html.duckduckgo.com/html/"
_LITE_SEARCH_URL = "https://lite.duckduckgo.com/lite/"
_WIKIPEDIA_API_URL = "https://en.wikipedia.org/w/api.php"

_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "en-US,en;q=0.9",
}
_TIMEOUT_SECONDS = 8


def _unwrap_ddg_redirect(href: str) -> str:
    """DuckDuckGo's result pages wrap outbound links behind a redirect
    like //duckduckgo.com/l/?uddg=<encoded target>. Unwrap it so the
    student gets the real destination URL, not a DDG bounce link."""
    if not href:
        return href
    if href.startswith("//"):
        href = "https:" + href
    parsed = urlparse(href)
    if "duckduckgo.com" in parsed.netloc and parsed.path == "/l/":
        target = parse_qs(parsed.query).get("uddg")
        if target:
            return unquote(target[0])
    return href


def _search_html_endpoint(query: str, max_results: int) -> list[dict]:
    """Primary attempt: html.duckduckgo.com/html/ (POST, a.result__a links)."""
    resp = requests.post(
        _HTML_SEARCH_URL, data={"q": query}, headers=_HEADERS, timeout=_TIMEOUT_SECONDS,
    )
    resp.raise_for_status()

    soup = BeautifulSoup(resp.text, "html.parser")
    results = []
    for a in soup.select("a.result__a"):
        title = a.get_text(strip=True)
        url = _unwrap_ddg_redirect(a.get("href", ""))
        if title and url:
            results.append({"title": title, "url": url})
        if len(results) >= max_results:
            break
    return results


def _search_lite_endpoint(query: str, max_results: int) -> list[dict]:
    """Fallback: lite.duckduckgo.com/lite/ (GET, plain <a> links) — used
    only when the primary endpoint errors out or returns nothing."""
    resp = requests.get(
        _LITE_SEARCH_URL, params={"q": query}, headers=_HEADERS, timeout=_TIMEOUT_SECONDS,
    )
    resp.raise_for_status()

    soup = BeautifulSoup(resp.text, "html.parser")
    results = []
    for a in soup.select("a"):
        href = a.get("href", "")
        if not href:
            continue
        url = _unwrap_ddg_redirect(href)
        # Skip DuckDuckGo's own nav/UI links (home, next-page, etc.) —
        # only keep links that unwrapped to a real external http(s) page.
        if not url.startswith("http") or "duckduckgo.com" in urlparse(url).netloc:
            continue
        title = a.get_text(strip=True)
        if title and url:
            results.append({"title": title, "url": url})
        if len(results) >= max_results:
            break
    return results


def _wikipedia_generator_search(gsrsearch: str, max_results: int) -> list[dict]:
    """One generator=search + prop=extracts call: returns hits in real
    relevance order, each with a short real snippet."""
    resp = requests.get(
        _WIKIPEDIA_API_URL,
        params={
            "action": "query",
            "generator": "search",
            "gsrsearch": gsrsearch,
            "gsrlimit": max(max_results * 2, 6),
            "prop": "extracts",
            "exintro": 1,
            "explaintext": 1,
            "exchars": 220,
            "format": "json",
            "utf8": 1,
        },
        headers=_HEADERS,
        timeout=_TIMEOUT_SECONDS,
    )
    resp.raise_for_status()

    data = resp.json()
    pages = list(data.get("query", {}).get("pages", {}).values())
    # `pages` is a dict keyed by page ID, not returned in relevance order —
    # each page's "index" field is its rank in the actual search results.
    pages.sort(key=lambda p: p.get("index", 999))

    results = []
    for page in pages:
        title = (page.get("title") or "").strip()
        extract = (page.get("extract") or "").strip()
        if not title or not extract:
            continue
        url = "https://en.wikipedia.org/wiki/" + title.replace(" ", "_")
        results.append({
            "title": f"{title} — Wikipedia",
            "url": url,
            "snippet": extract,
        })
        if len(results) >= max_results:
            break
    return results


def _search_wikipedia(topic: str, max_results: int) -> list[dict]:
    """Last-resort fallback: Wikipedia's public search API. This is a
    documented JSON endpoint, not a scrape, so it isn't subject to
    DuckDuckGo-style bot blocking.

    Searches with `intitle:` first — only pages whose TITLE contains the
    topic come back. This matters because a generic English word like
    "React" (the verb "to react" shows up across huge numbers of
    unrelated articles) will otherwise pull in anything that merely
    mentions "tutorial" or "guide" somewhere in its body text (a game
    location described as a "tutorial area", a person's "guide" credit,
    etc.) — completely unrelated to the actual topic. Falls back to a
    plain full-text search of the bare topic only if `intitle:` finds
    nothing (e.g. the topic doesn't literally appear in any title)."""
    results = _wikipedia_generator_search(f"intitle:{topic}", max_results)
    if results:
        return results
    return _wikipedia_generator_search(topic, max_results)


def find_study_resources(topic: str, max_results: int = 4) -> list[dict]:
    """Scrapes/looks up a handful of study-resource links for `topic`.

    Best-effort: tries each source in turn (see module docstring) and
    returns the first one with results, or [] (never raises) if all of
    them fail — so the caller can show a plain "couldn't find anything"
    message rather than crashing the chat turn.
    """
    if not topic or not topic.strip():
        return []

    topic_clean = topic.strip()
    ddg_query = f"{topic_clean} study guide tutorial notes"

    for label, search_fn, search_query in (
        ("html", _search_html_endpoint, ddg_query),
        ("lite", _search_lite_endpoint, ddg_query),
        ("wikipedia", _search_wikipedia, topic_clean),
    ):
        try:
            results = search_fn(search_query, max_results)
            if results:
                return results
            logger.warning(f"Study-resource {label} endpoint returned no results for topic={topic!r}")
        except requests.RequestException as e:
            logger.warning(f"Study-resource {label} endpoint request failed for topic={topic!r}: {e}")
        except Exception as e:
            logger.warning(f"Study-resource {label} endpoint parse failed for topic={topic!r}: {e}")

    return []
