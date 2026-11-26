import logging
import re
from typing import Callable
from urllib.parse import quote_plus

from jarvis.pc.windows import open_target
from jarvis.skills.base import Skill, words

logger = logging.getLogger(__name__)

WATCH_URL = "https://www.youtube.com/watch?v="
RESULTS_URL = "https://www.youtube.com/results?search_query="
TRIGGERS = {"play", "listen", "song", "music"}

VIDEO_ID = re.compile(r"^[A-Za-z0-9_-]{11}$")
QUERY = re.compile(r"\b(?:play|listen to)\s+(.+)", re.IGNORECASE)
TRAILING = re.compile(r"\s+(?:on|in)\s+youtube\W*$", re.IGNORECASE)


def find_youtube_video(query: str) -> tuple[str, str] | None:
    """Return (video id, title) of the top YouTube result, or None."""
    from yt_dlp import YoutubeDL

    options = {"quiet": True, "no_warnings": True, "extract_flat": True, "skip_download": True}
    with YoutubeDL(options) as ydl:
        info = ydl.extract_info(f"ytsearch1:{query}", download=False)

    entries = info.get("entries") or []
    if not entries:
        return None
    return entries[0]["id"], entries[0].get("title") or query


def extract_song(text: str) -> str:
    """Pull the song out of a sentence like 'play Lose Yourself on YouTube'."""
    match = QUERY.search(text)
    if not match:
        return ""
    return TRAILING.sub("", match.group(1))


class PlayMusicSkill(Skill):
    name = "play_music"
    description = (
        "Play a song or video on YouTube in the user's browser. "
        "Use when the user asks to play or listen to something."
    )
    parameters = {
        "type": "object",
        "properties": {
            "query": {"type": "string", "description": "The song, artist, or video to play."}
        },
        "required": ["query"],
    }
    direct = True

    def __init__(
        self,
        find: Callable[[str], tuple[str, str] | None] = find_youtube_video,
        launch: Callable[[str], None] = open_target,
    ) -> None:
        self._find = find
        self._launch = launch

    def matches(self, text: str) -> bool:
        return bool(words(text) & TRIGGERS)

    def handle(self, text: str) -> str:
        return self._play(extract_song(text))

    def run(self, arguments: dict) -> str:
        return self._play(str(arguments.get("query", "")))

    def _play(self, query: str) -> str:
        query = query.strip(" .?!\"'")
        if not query:
            return "What should I play?"

        try:
            found = self._find(query)
        except Exception as exc:
            logger.warning("YouTube lookup failed: %s", exc)
            found = None

        try:
            if found and VIDEO_ID.match(found[0]):
                video_id, title = found
                self._launch(WATCH_URL + video_id)
                return f"Playing {title}."
            self._launch(RESULTS_URL + quote_plus(query))
        except OSError as exc:
            logger.warning("Could not open browser: %s", exc)
            return "I couldn't open the browser."
        return f"I couldn't pick a video, so here are YouTube results for {query}."