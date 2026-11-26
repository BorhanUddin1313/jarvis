import logging
import re
from typing import Callable
from urllib.parse import quote_plus

from jarvis.pc.windows import open_target
from jarvis.skills.base import Skill, words

logger = logging.getLogger(__name__)

SITES = {
    "google": "https://www.google.com/search?q=",
    "youtube": "https://www.youtube.com/results?search_query=",
}
TRIGGERS = {"search", "google", "look"}

QUERY = re.compile(r"\b(?:search|google|look)(?:\s+(?:up|for|on|google))*\s+(.+)", re.IGNORECASE)
TRAILING = re.compile(
    r"(?:^|\s+)(?:on|in)\s+(?:google|youtube|the browser|browser)\W*$", re.IGNORECASE
)


def extract_query(text: str) -> str:
    """Pull the search words out of a sentence like 'search up Marvel on YouTube'."""
    match = QUERY.search(text)
    if not match:
        return ""
    return TRAILING.sub("", match.group(1))


class WebSearchSkill(Skill):
    name = "web_search"
    description = (
        "Search the web by opening a Google or YouTube results page in the user's browser. "
        "You cannot read the results yourself. To play a song or video, use play_music instead."
    )
    parameters = {
        "type": "object",
        "properties": {
            "query": {"type": "string", "description": "What to search for."},
            "site": {"type": "string", "enum": list(SITES), "description": "Where to search."},
        },
        "required": ["query"],
    }
    direct = True

    def __init__(self, launch: Callable[[str], None] = open_target) -> None:
        self._launch = launch

    def matches(self, text: str) -> bool:
        return bool(words(text) & TRIGGERS)

    def handle(self, text: str) -> str:
        site = "youtube" if "youtube" in words(text) else "google"
        return self._search(extract_query(text), site)

    def run(self, arguments: dict) -> str:
        site = str(arguments.get("site", "google")).lower()
        return self._search(str(arguments.get("query", "")), site)

    def _search(self, query: str, site: str) -> str:
        query = query.strip(" .?!\"'")
        if not query:
            return "What should I search for?"
        if site not in SITES:
            site = "google"
        try:
            self._launch(SITES[site] + quote_plus(query))
        except OSError as exc:
            logger.warning("Could not open browser: %s", exc)
            return "I couldn't open the browser."
        return f"Searching {site} for {query}."