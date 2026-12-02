"""
Resource-list summarizer.

Turns the raw {title, url} links returned by resource_scraper.py into a
short, ordered "start here, then here" blurb for the student — the
Fetch -> Filter -> Understand -> Recommend step on top of the plain
Search -> Dump-results list.

This is a thin, best-effort LLM pass: if the Groq API key isn't
configured, the `groq` package call fails, or anything else goes wrong,
it returns "" and the caller falls back to just showing the raw link
list (the previous behavior), so a summarization hiccup never breaks or
blocks the resource-fetcher response.
"""
import logging

from app.core.config import settings

logger = logging.getLogger(__name__)


def summarize_resources(topic: str, resources: list[dict], is_arabic: bool = False) -> str:
    """Best-effort 2-3 sentence suggested learning order over `resources`
    (a list of {title, url} dicts already found for `topic`). Returns ""
    on any failure or missing config — never raises."""
    if not resources or not settings.GROQ_API_KEY:
        return ""

    lines = []
    for r in resources:
        if not r.get("title"):
            continue
        if r.get("snippet"):
            lines.append(f"- {r['title']}: {r['snippet']}")
        else:
            lines.append(f"- {r['title']}")
    titles = "\n".join(lines)
    if not titles:
        return ""

    try:
        from groq import Groq

        client = Groq(api_key=settings.GROQ_API_KEY)

        system_prompt = (
            "You are a study-resource curator for an LMS. Given a topic and a "
            "short list of resource titles found on the web, write a brief "
            "2-3 sentence suggested learning order or starting point for a "
            "student who is new to the topic. Refer to the resources by "
            "their titles, not by number. Do not invent resources beyond "
            "the ones given, and do not include links or markdown formatting. "
            f"Reply in {'Arabic' if is_arabic else 'English'} only."
        )
        user_prompt = f"Topic: {topic}\nAvailable resources:\n{titles}"

        resp = client.chat.completions.create(
            model=settings.GROQ_MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.4,
            max_tokens=200,
        )
        return (resp.choices[0].message.content or "").strip()
    except Exception as e:
        logger.warning(f"Resource summarization failed for topic={topic!r}: {e}")
        return ""
