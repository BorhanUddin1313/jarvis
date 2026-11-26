import logging
import re
from datetime import datetime
from pathlib import Path
from typing import Callable

from jarvis.pc.windows import open_target
from jarvis.skills.base import Skill, words

logger = logging.getLogger(__name__)

NOTES_FILE = Path("data/notes.txt")
TRIGGERS = {"note", "notes", "write", "type", "jot"}

LEADING = re.compile(r"^.*?\b(?:write|type|note|jot)(?:\s+(?:down|that|this))*[\s:,]+", re.IGNORECASE)
TRAILING = re.compile(
    r"\s+(?:in|into|to|on)\s+(?:notepad|my notes|the notes|notes)\W*$", re.IGNORECASE
)


def extract_note(text: str) -> str:
    """Pull the note out of a sentence like 'type hello in Notepad'."""
    match = LEADING.search(text)
    if not match:
        return ""
    return TRAILING.sub("", text[match.end():])


class NoteSkill(Skill):
    name = "take_note"
    description = (
        "Save a short note to the user's notes file and show it in Notepad. "
        "The text must be exactly what the user asked to write; never make it up. "
        "If the user didn't say what to write, use an empty text."
    )
    parameters = {
        "type": "object",
        "properties": {"text": {"type": "string", "description": "The note to save."}},
        "required": ["text"],
    }
    direct = True

    def __init__(
        self,
        path: Path = NOTES_FILE,
        launch: Callable[[str], None] = open_target,
        now: Callable[[], datetime] = datetime.now,
    ) -> None:
        self._path = path
        self._launch = launch
        self._now = now

    def matches(self, text: str) -> bool:
        return bool(words(text) & TRIGGERS)

    def handle(self, text: str) -> str:
        return self._save(extract_note(text))

    def run(self, arguments: dict) -> str:
        return self._save(str(arguments.get("text", "")))

    def _save(self, text: str) -> str:
        text = text.strip(" .!?\"'")
        if not text:
            return "What should I write down?"

        self._path.parent.mkdir(parents=True, exist_ok=True)
        with self._path.open("a", encoding="utf-8") as notes:
            notes.write(f"{self._now():%Y-%m-%d %H:%M}  {text}\n")

        try:
            self._launch(str(self._path.resolve()))
        except OSError as exc:
            logger.warning("Could not open notes: %s", exc)
        return "Added to your notes."