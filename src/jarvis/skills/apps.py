import logging
from typing import Callable

from jarvis.pc.windows import open_target
from jarvis.skills.base import Skill, words

logger = logging.getLogger(__name__)

# The ONLY things JARVIS may open. The LLM chooses a name; it never sees or writes a command.
APPS = {
    "notepad": "notepad.exe",
    "calculator": "calc.exe",
    "explorer": "explorer.exe",
    "settings": "ms-settings:",
    "browser": "https://www.google.com",
    "youtube": "https://www.youtube.com",
    "spotify": "spotify:",
}
ALIASES = {"calc": "calculator", "chrome": "browser", "google": "browser", "files": "explorer"}
TRIGGERS = {"open", "launch"}


def resolve(name: str) -> str | None:
    """Turn what the user or LLM said into an allowed app name, or None."""
    name = name.strip().lower()
    name = ALIASES.get(name, name)
    return name if name in APPS else None


class OpenAppSkill(Skill):
    name = "open_app"
    description = (
        "Open an application or website on the user's computer. "
        "Only these are allowed: " + ", ".join(APPS) + "."
    )
    parameters = {
        "type": "object",
        "properties": {
            "app": {"type": "string", "enum": list(APPS), "description": "Which app to open."}
        },
        "required": ["app"],
    }
    direct = True

    def __init__(self, launch: Callable[[str], None] = open_target) -> None:
        self._launch = launch

    def matches(self, text: str) -> bool:
        return bool(words(text) & TRIGGERS)

    def handle(self, text: str) -> str:
        for word in words(text):
            app = resolve(word)
            if app:
                return self._open(app)
        return f"Which app? I can open {', '.join(APPS)}."

    def run(self, arguments: dict) -> str:
        app = resolve(str(arguments.get("app", "")))
        if app is None:
            return f"I can't open that. I can open {', '.join(APPS)}."
        return self._open(app)

    def _open(self, app: str) -> str:
        try:
            self._launch(APPS[app])
        except OSError as exc:
            logger.warning("Could not open %s: %s", app, exc)
            return f"I couldn't open {app}. Is it installed?"
        return f"Opening {app}."